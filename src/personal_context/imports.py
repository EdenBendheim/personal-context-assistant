"""Inspect exports and deduplication through read-only database access."""

from contextlib import closing, contextmanager
from dataclasses import dataclass
from pathlib import Path
import hashlib
import io
import json
import re
import sqlite3
from tempfile import TemporaryDirectory

from .import_staging import stage_records
from .memory import nonempty, scope
from .messages import (ImportRecord, Message, scan_discord_csv, scan_discord_csv_lines,
                       scan_jsonl, scan_jsonl_lines, scan_mbox)
from .store import Store


MAX_REPORTED_ERRORS = 100
MAX_REVIEW_IMPORT_BYTES = 1_048_576
MAX_REVIEW_SAMPLE_ROWS = 5
MAX_REVIEW_SAMPLE_METADATA = 120
MAX_REVIEW_SAMPLE_BODY = 160
ID_CONFLICT = "Message identifier conflicts with different normalized content"


class StaleImportPreview(ValueError):
    """The requested preview no longer matches the checked import."""


@dataclass
class ImportPlan:
    messages: list[Message]
    report: dict


def _file_import(path, format, owner, contact, thread):
    if format == "discord-csv":
        if not all((owner, contact, thread)):
            raise ValueError("Discord import requires --owner, --contact, and --thread")
        owner, mapping = _discord_mapping(owner, contact, thread)
        mapping = {"owner": owner, **mapping}
        records = scan_discord_csv(path, author=owner, recipient=mapping["contact"], thread=mapping["thread"])
        return records, mapping
    if format == "mbox":
        return scan_mbox(path), None
    if format == "jsonl":
        return scan_jsonl(path), None
    raise ValueError("Unsupported import format")


def _inspect(staged, connection, format, db, *, scope_owner=None, mapping=None):
    snapshot = hashlib.sha256()

    def remember(*fields):
        snapshot.update(json.dumps(fields, separators=(",", ":")).encode("utf-8") + b"\n")

    remember("import-preview-v1", format, str(db))
    if scope_owner is not None:
        remember("review-owner-v1", scope_owner)
    if mapping is not None:
        remember("discord-mapping", mapping)
    staged.reset_plan()
    report = dict(format=format, valid=0, invalid=0, skipped=0, duplicates=0, conflicts=0,
                  would_insert=0, errors=[], skip_reasons={})

    if mapping is not None:
        report["mapping"] = mapping

    def add_error(number, reason):
        if len(report["errors"]) < MAX_REPORTED_ERRORS:
            report["errors"].append(dict(record=number, reason=reason))

    for position, record in enumerate(staged.records(), 1):
        if record.error:
            report["invalid"] += 1
            add_error(record.number, record.error)
            continue
        if record.skipped:
            report["skipped"] += 1
            reasons = report["skip_reasons"]
            reasons[record.skipped] = reasons.get(record.skipped, 0) + 1
            remember(record.number, "skip", record.skipped)
            continue
        message = record.message
        report["valid"] += 1
        key = (message.source, message.id)
        fingerprint = message.fingerprint
        previous = staged.previous_fingerprint(key)
        if previous is None and connection is not None:
            row = connection.execute(
                "SELECT fingerprint FROM messages WHERE source = ? AND id = ?", key).fetchone()
            previous = row[0] if row is not None else None
        if previous is not None and previous != fingerprint:
            report["conflicts"] += 1
            add_error(record.number, ID_CONFLICT)
            continue
        known_content = staged.has_fingerprint(fingerprint)
        if previous is None and not known_content and connection is not None:
            known_content = connection.execute(
                "SELECT 1 FROM messages WHERE fingerprint = ?", (fingerprint,)).fetchone() is not None
        duplicate = previous is not None or known_content
        # Reserve aliases even when content deduplicates to an existing record.
        staged.remember(key, fingerprint, None if duplicate else position)
        if duplicate:
            report["duplicates"] += 1
            remember(record.number, key, fingerprint, "duplicate")
        else:
            report["would_insert"] += 1
            remember(record.number, key, fingerprint, "insert")
    report["errors_omitted"] = report["invalid"] + report["conflicts"] - len(report["errors"])
    report["ready"] = report["invalid"] == 0 and report["conflicts"] == 0
    report["preview_sha256"] = snapshot.hexdigest() if report["ready"] else None
    return report


def _inspect_path(staged, db, format, *, scope_owner=None, mapping=None):
    if not db.exists():
        return _inspect(staged, None, format, db, scope_owner=scope_owner, mapping=mapping)
    with closing(sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)) as connection:
        connection.execute("BEGIN")
        # Fail consistently even for empty exports against an unsupported store.
        connection.execute("SELECT source, id, fingerprint FROM messages LIMIT 0")
        return _inspect(staged, connection, format, db, scope_owner=scope_owner, mapping=mapping)


@contextmanager
def _planned(records, db, format, *, scope_owner=None, mapping=None):
    destination = Path(db).resolve()
    with stage_records(records) as staged:
        yield destination, staged, _inspect_path(staged, destination, format, scope_owner=scope_owner, mapping=mapping)


def plan_import(path: str | Path, *, db: str | Path, format: str = "jsonl",
                owner: str | None = None, contact: str | None = None,
                thread: str | None = None) -> ImportPlan:
    """Return both inspection counts and a materialized list of candidate messages."""
    records, mapping = _file_import(path, format, owner, contact, thread)
    with _planned(records, db, format, mapping=mapping) as (_, staged, report):
        return ImportPlan(list(staged.messages()), report)


def preview_import(path: str | Path, *, db: str | Path, format: str = "jsonl",
                   owner: str | None = None, contact: str | None = None,
                   thread: str | None = None) -> dict:
    """Return inspection counts without materializing candidate messages."""
    records, mapping = _file_import(path, format, owner, contact, thread)
    with _planned(records, db, format, mapping=mapping) as (_, _, report):
        return report | {"preview": True, "inserted": 0}


def _review_mapping(format, owner, contact, thread):
    if format != "discord-csv":
        if contact is not None or thread is not None:
            raise ValueError("Contact and channel mapping are only used for Discord CSV")
        return None
    _, mapping = _discord_mapping(owner, contact, thread)
    return mapping


def _discord_mapping(owner, contact, thread):
    owner, contact = scope(owner, contact)
    thread = nonempty(thread, "Channel ID")
    if any(len(value) > 256 or not value.isprintable() for value in (contact, thread)):
        raise ValueError("Contact and channel IDs must be printable and at most 256 characters")
    return owner, dict(contact=contact, thread=thread)


def _uploaded_records(payload, format, owner, mapping):
    if format == "jsonl":
        with io.StringIO(payload.decode("utf-8-sig", errors="surrogateescape"), newline=None) as stream:
            yield from scan_jsonl_lines(stream)
    elif format == "discord-csv":
        content = payload.decode("utf-8-sig", errors="surrogateescape")
        with io.StringIO(content, newline="") as stream:
            yield from scan_discord_csv_lines(stream, author=owner, recipient=mapping["contact"],
                                              thread=mapping["thread"])
    elif format == "mbox":
        # The standard MBOX reader requires a seekable file.
        with TemporaryDirectory() as scratch:
            path = Path(scratch) / "upload"
            path.write_bytes(payload)
            yield from scan_mbox(path, owner=owner)
    else:
        raise ValueError("Unsupported review import format")


def _review_records(payload, owner, format, mapping):
    if not isinstance(payload, bytes) or not 0 < len(payload) <= MAX_REVIEW_IMPORT_BYTES:
        raise ValueError(f"Review import must be between 1 and {MAX_REVIEW_IMPORT_BYTES:,} bytes")
    for record in _uploaded_records(payload, format, owner, mapping):
        message = record.message
        if message is None or owner in (message.author, message.recipient):
            yield record
        else:
            yield ImportRecord(record.number, error="Message does not involve the review owner")


def _preview_excerpt(value, limit):
    return value if len(value) <= limit else value[:limit - 1] + "…"


def _review_sample(staged):
    sample = []
    for record in staged.candidates(MAX_REVIEW_SAMPLE_ROWS):
        message = record.message
        item = {name: _preview_excerpt(getattr(message, name), MAX_REVIEW_SAMPLE_METADATA)
                for name in ("id", "source", "thread", "author", "recipient", "timestamp")}
        item.update(record=record.number, body_excerpt=_preview_excerpt(message.body, MAX_REVIEW_SAMPLE_BODY))
        sample.append(item)
    return sample


def preview_review_import(payload: bytes, *, db: str | Path, owner: str, format: str = "jsonl",
                          contact: str | None = None, thread: str | None = None) -> dict:
    """Inspect a bounded upload in the launch owner's scope."""
    scope_owner = nonempty(owner, "Owner").casefold()
    mapping = _review_mapping(format, scope_owner, contact, thread)
    records = _review_records(payload, scope_owner, format, mapping)
    with _planned(records, db, format, scope_owner=scope_owner, mapping=mapping) as (_, staged, report):
        sample = _review_sample(staged) if report["ready"] else []
        return report | {"preview": True, "inserted": 0, "candidate_sample": sample}


def apply_import(path: str | Path, *, db: str | Path, expected_preview: str | None = None,
                 format: str = "jsonl", owner: str | None = None, contact: str | None = None,
                 thread: str | None = None) -> dict:
    """Insert staged candidates atomically, optionally binding them to a preview."""
    records, mapping = _file_import(path, format, owner, contact, thread)
    return _apply_records(records, db, format, expected_preview, mapping=mapping)


def apply_review_import(payload: bytes, *, db: str | Path, owner: str, expected_preview: str,
                        format: str = "jsonl", contact: str | None = None,
                        thread: str | None = None) -> dict:
    """Apply a checked upload to the existing review database."""
    scope_owner = nonempty(owner, "Owner").casefold()
    mapping = _review_mapping(format, scope_owner, contact, thread)
    records = _review_records(payload, scope_owner, format, mapping)
    return _apply_records(records, db, format, expected_preview, scope_owner=scope_owner, mapping=mapping)


def _apply_records(records, db, format, expected_preview, *, scope_owner=None, mapping=None):
    if (scope_owner is not None or expected_preview is not None) and (
            not isinstance(expected_preview, str) or re.fullmatch(r"[0-9a-f]{64}", expected_preview) is None):
        raise ValueError("Expected preview must be a lowercase SHA-256 digest")

    def require_match(report):
        if expected_preview is not None and report["preview_sha256"] != expected_preview:
            raise StaleImportPreview("Import preview is stale or blocked; run preview again")

    with _planned(records, db, format, scope_owner=scope_owner, mapping=mapping) as (destination, staged, report):
        require_match(report)
        if not report["ready"]:
            return report | {"preview": False, "inserted": 0}
        if scope_owner is None:
            destination.parent.mkdir(parents=True, exist_ok=True)
        elif not destination.is_file():
            raise ValueError("Local database no longer exists")
        create = scope_owner is None and not destination.exists()
        with closing(Store(str(destination), create=create)) as store:
            with store.connection:
                store.connection.execute("BEGIN IMMEDIATE")
                # Replan from the same parsed records in the writer snapshot.
                report = _inspect(staged, store.connection, format, destination, scope_owner=scope_owner, mapping=mapping)
                require_match(report)
                if not report["ready"]:
                    raise ValueError(ID_CONFLICT + "; no messages imported")
                inserted = store._insert_planned(staged.messages())
                if inserted != report["would_insert"]:
                    raise ValueError("Database differed from the checked import plan; no messages imported")
    return report | {"preview": False, "inserted": inserted}


def apply_previewed_import(path: str | Path, *, db: str | Path, expected_preview: str,
                           format: str = "jsonl", owner: str | None = None, contact: str | None = None,
                           thread: str | None = None) -> dict:
    """Require the reviewed preview digest before applying an import."""
    if expected_preview is None:
        raise ValueError("Expected preview must be a lowercase SHA-256 digest")
    return apply_import(path, db=db, expected_preview=expected_preview,
                        format=format, owner=owner, contact=contact, thread=thread)
