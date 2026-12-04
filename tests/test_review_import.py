from contextlib import closing
import json
from pathlib import Path
import tempfile
import unittest

from personal_context.imports import (MAX_REVIEW_IMPORT_BYTES, StaleImportPreview,
                                      apply_review_import, preview_import, preview_review_import)
from personal_context.store import Store


def mbox_mail(identifier, *, author, recipients, body="Synthetic mail", content_type="text/plain"):
    return (f"From nobody Tue Sep 01 10:00:00 2026\n"
            f"From: {author}\nTo: {recipients}\nDate: Tue, 1 Sep 2026 10:00:00 +0000\n"
            f"Message-ID: <{identifier}@example.invalid>\nContent-Type: {content_type}\n\n{body}\n\n").encode()


OWNER = "owner@example.invalid"
CONTACT = "contact@example.invalid"


def message(identifier, **changes):
    return json.dumps(dict(id=identifier, source="synthetic", thread="test", author=OWNER,
                           recipient=CONTACT, timestamp="2026-11-23T00:00:00Z",
                           body="Synthetic test message") | changes).encode()


class ReviewImportTests(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.db = Path(folder) / "review.sqlite"

    def test_mixed_and_malformed_rows_block_preview_without_leaking_content(self):
        payload = b"\xef\xbb\xbf" + b"\r\n".join([
            message("outbound"), b"", b'{"body":"\xff"}',
            message("foreign", author="foreign@example.invalid"),
            message("inbound", author=CONTACT, recipient=OWNER, body="Another synthetic message"),
        ])
        report = preview_review_import(payload, db=self.db, owner=OWNER.upper())
        self.assertEqual((report["would_insert"], report["skipped"], report["invalid"]), (2, 1, 2))
        self.assertEqual(report["errors"], [
            {"record": 3, "reason": "Invalid UTF-8"},
            {"record": 4, "reason": "Message does not involve the review owner"},
        ])
        self.assertIsNone(report["preview_sha256"])
        self.assertEqual(report["candidate_sample"], [])
        self.assertFalse(report["ready"])
        self.assertFalse(self.db.exists())

    def test_preview_sample_contains_bounded_new_rows_from_the_same_plan(self):
        old = message("existing")
        body = "🧪" * 180 + "\n> quoted text"
        rows = [old, b"", message("first", author=CONTACT, recipient=OWNER, body=body, thread="x" * 121)]
        rows += [message(str(i), body=f"Synthetic line {i}") for i in range(2, 8)]
        payload = b"\n".join(rows)
        with closing(Store(str(self.db))) as store:
            previous = preview_review_import(old, db=self.db, owner=OWNER)
            apply_review_import(old, db=self.db, owner=OWNER, expected_preview=previous["preview_sha256"])
            preview = preview_review_import(payload, db=self.db, owner=OWNER)
            self.assertEqual((preview["would_insert"], preview["duplicates"], preview["skipped"]), (7, 1, 1))
            sample = preview["candidate_sample"]
            self.assertEqual([item["record"] for item in sample], [3, 4, 5, 6, 7])
            self.assertEqual(sample[0], {
                "record": 3, "id": "first", "source": "synthetic", "thread": "x" * 119 + "…",
                "author": CONTACT, "recipient": OWNER, "timestamp": "2026-11-23T00:00:00.000000+00:00",
                "body_excerpt": "🧪" * 159 + "…",
            })
            digest = preview["preview_sha256"]
            modified_input = b"\n".join(rows[:-1] + [message("7", body="New wording outside the sample")])
            self.assertEqual(preview_review_import(modified_input, db=self.db, owner=OWNER)["candidate_sample"],
                             sample)
            with self.assertRaises(StaleImportPreview):
                apply_review_import(modified_input, db=self.db, owner=OWNER, expected_preview=digest)
            self.assertEqual(store.connection.execute("SELECT COUNT(*) FROM messages").fetchone()[0], 1)
            applied = apply_review_import(payload, db=self.db, owner=OWNER, expected_preview=digest)
            self.assertNotIn("candidate_sample", applied)
            self.assertEqual(applied["inserted"], 7)
            self.assertEqual(preview_review_import(payload, db=self.db, owner=OWNER)["candidate_sample"], [])

    def test_digest_is_bound_to_normalized_owner_and_separate_from_cli(self):
        payload = message("one")
        export = self.db.with_suffix(".jsonl")
        export.write_bytes(payload)

        def digest(owner):
            report = preview_review_import(payload, db=self.db, owner=owner)
            self.assertTrue(report["ready"])
            return report["preview_sha256"]

        self.assertEqual(digest(OWNER), digest(f" {OWNER.upper()} "))
        self.assertNotEqual(digest(OWNER), digest(CONTACT))
        self.assertNotEqual(digest(OWNER), preview_import(export, db=self.db)["preview_sha256"])

    def test_empty_and_oversize_uploads_are_rejected(self):
        for payload in (b"", b"x" * (MAX_REVIEW_IMPORT_BYTES + 1)):
            with self.subTest(size=len(payload)), self.assertRaisesRegex(ValueError, "between 1 and"):
                preview_review_import(payload, db=self.db, owner=OWNER)

    def test_apply_attaches_only_the_reviewed_messages_and_rejects_replay(self):
        with closing(Store(str(self.db))) as store:
            payload = message("one")
            preview = preview_review_import(payload, db=self.db, owner=OWNER)
            digest = preview["preview_sha256"]
            for changed, owner in [
                (payload, CONTACT),
                (message("one", body="Changed synthetic text"), OWNER),
                (payload + b"\n" + message("foreign", recipient=CONTACT, author="foreign"), OWNER),
            ]:
                with self.subTest(owner=owner), self.assertRaises(StaleImportPreview):
                    apply_review_import(changed, db=self.db, owner=owner, expected_preview=digest)
            self.assertEqual(store.connection.execute("SELECT COUNT(*) FROM messages").fetchone()[0], 0)
            result = apply_review_import(payload, db=self.db, owner=OWNER, expected_preview=digest)
            self.assertEqual(result["inserted"], 1)
            self.assertFalse(result["preview"])
            with self.assertRaises(StaleImportPreview):
                apply_review_import(payload, db=self.db, owner=OWNER, expected_preview=digest)
            self.assertEqual(store.connection.execute("SELECT COUNT(*) FROM messages").fetchone()[0], 1)

    def test_apply_requires_a_digest_and_never_recreates_a_missing_database(self):
        payload = message("one")
        with self.assertRaisesRegex(ValueError, "lowercase SHA-256"):
            apply_review_import(payload, db=self.db, owner=OWNER, expected_preview=None)
        with closing(Store(str(self.db))):
            digest = preview_review_import(payload, db=self.db, owner=OWNER)["preview_sha256"]
        self.db.unlink()
        with self.assertRaisesRegex(ValueError, "no longer exists"):
            apply_review_import(payload, db=self.db, owner=OWNER, expected_preview=digest)
        self.assertFalse(self.db.exists())

    def test_mbox_scope_skips_foreign_mail_and_filters_inbound_group_recipients(self):
        other = "other@example.invalid"
        payload = b"".join([
            mbox_mail("incoming", author=CONTACT, recipients=f"{other}, {OWNER}"),
            mbox_mail("outgoing", author=OWNER, recipients=f"{other}, {CONTACT}"),
            mbox_mail("foreign", author=other, recipients=CONTACT, body="Unrelated synthetic mail"),
            mbox_mail("html", author=CONTACT, recipients=OWNER, content_type="text/html"),
        ])
        with closing(Store(str(self.db))) as store:
            report = preview_review_import(payload, db=self.db, owner=OWNER, format="mbox")
            self.assertEqual((report["would_insert"], report["skipped"], report["invalid"]), (3, 3, 0))
            self.assertEqual(report["skip_reasons"], {
                "Message does not involve the review owner": 2,
                "No supported plain-text body": 1,
            })
            digest = report["preview_sha256"]
            with self.assertRaises(StaleImportPreview):
                apply_review_import(payload, db=self.db, owner=OWNER, expected_preview=digest)
            result = apply_review_import(payload, db=self.db, owner=OWNER, format="mbox",
                                         expected_preview=digest)
            self.assertEqual(result["inserted"], 3)
            self.assertEqual(result["skip_reasons"], report["skip_reasons"])
            stored = store.connection.execute("SELECT author, recipient FROM messages")
            self.assertEqual({(CONTACT, OWNER), (OWNER, CONTACT), (OWNER, other)}, {tuple(row) for row in stored})

    def test_non_mbox_upload_reports_an_error_without_creating_a_database(self):
        report = preview_review_import(message("one"), db=self.db, owner=OWNER, format="mbox")
        self.assertFalse(report["ready"])
        self.assertEqual(report["errors"], [{"record": 1, "reason": "MBOX must start with a From envelope line"}])
        self.assertFalse(self.db.exists())

    def test_mbox_skips_unrelated_mail_before_body_and_date_validation(self):
        broken = mbox_mail("broken", author=CONTACT, recipients="other@example.invalid",
                           content_type="text/plain; charset=invalid-charset")
        payload = broken.replace(b"Date: Tue, 1 Sep 2026 10:00:00 +0000", b"Date: unknown")
        payload += mbox_mail("valid", author=CONTACT, recipients=OWNER.upper())
        report = preview_review_import(payload, db=self.db, owner=OWNER, format="mbox")
        self.assertTrue(report["ready"])
        self.assertEqual((report["would_insert"], report["skipped"]), (1, 1))

        owned = payload.replace(b"To: other@example.invalid", f"To: {OWNER}".encode())
        report = preview_review_import(owned, db=self.db, owner=OWNER, format="mbox")
        self.assertFalse(report["ready"])
        self.assertEqual(report["errors"], [{"record": 1, "reason": "Unsupported text character encoding"}])
        self.assertFalse(self.db.exists())

    def test_discord_review_assigns_owner_and_binds_mapping_to_preview(self):
        payload = b'ID,Timestamp,Contents\n1,2026-09-01 12:00:00,"Synthetic demo, Thursday"\n'
        options = dict(db=self.db, owner=OWNER, format="discord-csv", contact=CONTACT.upper(),
                       thread="channel-1")
        with closing(Store(str(self.db))) as store:
            preview = preview_review_import(payload, **options)
            self.assertEqual(preview["mapping"], dict(contact=CONTACT, thread="channel-1"))
            digest = preview["preview_sha256"]
            for changed in (dict(contact="different@example.invalid"), dict(thread="channel-2")):
                with self.assertRaises(StaleImportPreview):
                    apply_review_import(payload, expected_preview=digest, **(options | changed))
            result = apply_review_import(payload, expected_preview=digest, **options)
            self.assertEqual(result["inserted"], 1)
            row = store.connection.execute("SELECT author, recipient, thread FROM messages").fetchone()
            self.assertEqual(tuple(row), (OWNER, CONTACT, "channel-1"))

    def test_discord_mapping_is_required_even_for_a_header_only_export(self):
        payload = b'ID,Timestamp,Contents\n'
        options = dict(db=self.db, owner=OWNER, format="discord-csv")
        for changes in (dict(contact=OWNER, thread="channel"), dict(contact=CONTACT),
                        dict(contact=CONTACT, thread="\x00"), dict(contact=CONTACT, thread="x"*257)):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                preview_review_import(payload, **options, **changes)
        first = preview_review_import(payload, **options, contact=CONTACT, thread="first")
        second = preview_review_import(payload, **options, contact=CONTACT, thread="second")
        self.assertNotEqual(first["preview_sha256"], second["preview_sha256"])
