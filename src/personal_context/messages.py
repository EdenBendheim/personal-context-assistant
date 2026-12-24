"""Normalize export formats without contacting Gmail or Discord."""

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from email.errors import InvalidBase64CharactersDefect, InvalidBase64LengthDefect, InvalidBase64PaddingDefect
from email.utils import getaddresses, parsedate_to_datetime
import csv
import hashlib
import json
import mailbox
from pathlib import Path
import re
from typing import Iterable, Iterator

from .strict_json import DuplicateJSONField, unique_object


def utc_timestamp(value: str) -> str:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Message timestamps must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat(timespec="microseconds")


def strip_quotes(body: str) -> str:
    """Conservatively remove common email quote blocks, not arbitrary prose."""
    kept = []
    for line in body.splitlines():
        if re.match(r"^\s*(On .+wrote:|-----Original Message-----)\s*$", line):
            break
        if not line.lstrip().startswith(">"):
            kept.append(line.rstrip())
    return "\n".join(kept).strip()


@dataclass(frozen=True)
class Message:
    id: str
    source: str
    thread: str
    author: str
    recipient: str
    timestamp: str
    body: str

    @classmethod
    def from_dict(cls, raw: dict) -> "Message":
        fields = {name: raw[name] for name in cls.__dataclass_fields__}
        if any(not isinstance(value, str) for value in fields.values()):
            raise ValueError("All message fields must be strings")
        # JSON escapes can decode to lone surrogates that SQLite cannot encode.
        for value in fields.values():
            value.encode("utf-8")
        fields = {name: value.strip() for name, value in fields.items()}
        fields["timestamp"] = utc_timestamp(fields["timestamp"])
        fields["author"] = fields["author"].casefold()
        fields["recipient"] = fields["recipient"].casefold()
        fields["body"] = strip_quotes(fields["body"])
        if any(not value for value in fields.values()):
            raise ValueError("Messages require nonempty IDs, provenance, participants, time, and body")
        return cls(**fields)

    @property
    def fingerprint(self) -> str:
        # Provider IDs are intentionally excluded so duplicate exports deduplicate.
        fields = asdict(self)
        del fields["id"]
        return hashlib.sha256(json.dumps(fields, sort_keys=True).encode()).hexdigest()


@dataclass(frozen=True)
class ImportRecord:
    number: int
    message: Message | None = None
    error: str | None = None
    skipped: str | None = None


def _normalize(number: int, raw: dict) -> ImportRecord:
    try:
        return ImportRecord(number, message=Message.from_dict(raw))
    except KeyError as exc:
        return ImportRecord(number, error=f"Missing required field {exc}")
    except (ValueError, TypeError, OverflowError):
        # Reports never include raw message bodies or invalid field values.
        return ImportRecord(number, error="Invalid fields, empty body, or timestamp")


def scan_jsonl(path: str | Path) -> Iterator[ImportRecord]:
    # Preserve physical line numbering (including CRLF/CR inputs) and isolate
    # decode failures to a single line instead of losing a whole read buffer.
    with Path(path).open(encoding="utf-8-sig", errors="surrogateescape") as stream:
        yield from scan_jsonl_lines(stream)


def scan_jsonl_lines(lines: Iterable[str]) -> Iterator[ImportRecord]:
    for number, line in enumerate(lines, 1):
        try:
            line.encode("utf-8")
        except UnicodeEncodeError:
            yield ImportRecord(number, error="Invalid UTF-8")
            continue
        if not line.strip():
            yield ImportRecord(number, skipped="Blank line")
            continue
        try:
            raw = json.loads(line, object_pairs_hook=unique_object)
        except DuplicateJSONField:
            yield ImportRecord(number, error="Duplicate JSON field")
            continue
        except (ValueError, RecursionError):
            yield ImportRecord(number, error="Malformed JSON")
            continue
        if not isinstance(raw, dict):
            yield ImportRecord(number, error="Expected a JSON object")
        else:
            yield _normalize(number, raw)


def _strict(records: Iterator[ImportRecord]) -> Iterator[Message]:
    for record in records:
        if record.error:
            raise ValueError(f"Invalid message at record {record.number}: {record.error}")
        if record.message:
            yield record.message


def read_jsonl(path: str | Path) -> Iterator[Message]:
    yield from _strict(scan_jsonl(path))


def _plain_text_parts(mail):
    pending = [mail]
    while pending:
        part = pending.pop()
        if part.get_content_disposition() == "attachment":
            continue
        if part.get_content_maintype() == "multipart" and part.is_multipart():
            pending.extend(reversed(part.get_payload()))
        elif part.get_content_type() == "text/plain":
            yield part


def _decode_text_part(part):
    payload = part.get_payload(decode=True)
    if any(isinstance(defect, (InvalidBase64CharactersDefect, InvalidBase64LengthDefect,
                               InvalidBase64PaddingDefect)) for defect in part.defects):
        raise ValueError("Invalid Base64 text body")
    try:
        return payload.decode(part.get_content_charset() or "utf-8") if payload else ""
    except LookupError:
        raise ValueError("Unsupported text character encoding") from None
    except UnicodeDecodeError:
        raise ValueError("Invalid text body for declared character encoding") from None


def _mail_participants(mail):
    authors = getaddresses(mail.get_all("From", []))
    author = authors[0][1] if authors else ""
    recipients = [address for _, address in getaddresses(mail.get_all("To", []))]
    if not author or not recipients or not all(recipients):
        raise ValueError("Missing participants")
    return author, recipients


def scan_mbox(path: str | Path, *, owner: str | None = None) -> Iterator[ImportRecord]:
    """Read plain-text MBOX mail, optionally selecting the normalized owner first."""
    with Path(path).open("rb") as stream:
        prefix = stream.read(5)
    if prefix and prefix != b"From ":
        yield ImportRecord(1, error="MBOX must start with a From envelope line")
        return
    box = mailbox.mbox(str(path), create=False)
    try:
        for number, mail in enumerate(box, 1):
            if owner is not None:
                try:
                    author, recipients = _mail_participants(mail)
                except (ValueError, TypeError):
                    yield ImportRecord(number, error="Missing or invalid From or To header")
                    continue
                if author.casefold() != owner:
                    matching = []
                    for recipient in recipients:
                        if recipient.casefold() == owner:
                            matching.append(recipient)
                        else:
                            yield ImportRecord(number, skipped="Message does not involve the review owner")
                    if not matching:
                        continue
                    recipients = matching
            try:
                text = [body for part in _plain_text_parts(mail) if (body := _decode_text_part(part))]
            except ValueError as error:
                yield ImportRecord(number, error=str(error))
                continue
            if not text:
                yield ImportRecord(number, skipped="No supported plain-text body")
                continue
            try:
                if owner is None:
                    author, recipients = _mail_participants(mail)
                timestamp = parsedate_to_datetime(mail["Date"]).isoformat()
            except (ValueError, TypeError, IndexError, AttributeError):
                yield ImportRecord(number, error="Missing or invalid From, To, or Date header")
                continue
            body = "\n".join(text)
            message_id = mail.get("Message-ID") or hashlib.sha256(mail.as_bytes()).hexdigest()
            thread = mail.get("X-GM-THRID") or mail.get("References", "").split()[:1]
            if isinstance(thread, list):
                thread = thread[0] if thread else message_id
            for recipient in recipients:
                yield _normalize(number, dict(id=f"{message_id}:{recipient}", source="gmail", thread=thread,
                                             author=author, recipient=recipient, timestamp=timestamp, body=body))
    finally:
        box.close()


def read_mbox(path: str | Path) -> Iterator[Message]:
    yield from _strict(scan_mbox(path))


def scan_discord_csv(path: str | Path, *, author: str, recipient: str, thread: str) -> Iterator[ImportRecord]:
    """Official Discord package CSVs contain the account owner's outbound messages.

    Channel/contact mapping is supplied explicitly; incoming messages are not inferred.
    Export timestamps without a suffix are interpreted as UTC.
    """
    with Path(path).open(encoding="utf-8-sig", errors="surrogateescape", newline="") as stream:
        yield from scan_discord_csv_lines(stream, author=author, recipient=recipient, thread=thread)


def _valid_utf8_fields(fields):
    try:
        for field in fields:
            field.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def scan_discord_csv_lines(lines: Iterable[str], *, author: str, recipient: str,
                           thread: str) -> Iterator[ImportRecord]:
    reader = csv.reader(lines, strict=True)
    try:
        columns = next(reader, [])
    except csv.Error:
        yield ImportRecord(1, error="Malformed CSV header")
        return
    if not _valid_utf8_fields(columns):
        yield ImportRecord(1, error="Invalid UTF-8")
        return
    if not {"ID", "Timestamp", "Contents"}.issubset(columns):
        yield ImportRecord(1, error="Expected Discord export columns ID, Timestamp, Contents")
        return
    if len(set(columns)) != len(columns):
        yield ImportRecord(1, error="Duplicate CSV column")
        return
    while True:
        number = reader.line_num + 1
        try:
            values = next(reader)
        except StopIteration:
            return
        except csv.Error:
            yield ImportRecord(number, error="Malformed CSV quoting or field size")
            return
        if not values:
            continue
        if not _valid_utf8_fields(values):
            yield ImportRecord(number, error="Invalid UTF-8")
            continue
        if len(values) != len(columns):
            yield ImportRecord(number, error="Malformed CSV row")
            continue
        row = dict(zip(columns, values))
        if not row["Contents"].strip():
            yield ImportRecord(number, skipped="Empty outbound message")
            continue
        try:
            timestamp = row["Timestamp"].strip()
            if datetime.fromisoformat(timestamp.replace("Z", "+00:00")).tzinfo is None:
                timestamp += "+00:00"
        except ValueError:
            yield ImportRecord(number, error="Invalid timestamp")
            continue
        yield _normalize(number, dict(id=row["ID"], source="discord", thread=thread,
                                     author=author, recipient=recipient, timestamp=timestamp,
                                     body=row["Contents"]))


def read_discord_csv(path: str | Path, *, author: str, recipient: str, thread: str) -> Iterator[Message]:
    yield from _strict(scan_discord_csv(path, author=author, recipient=recipient, thread=thread))
