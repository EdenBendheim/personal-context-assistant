from email.message import EmailMessage
from pathlib import Path
import mailbox
import tempfile
import unittest

from personal_context.imports import apply_import, preview_import
from personal_context.messages import scan_mbox


def email_message(identifier, *, author="owner@example.invalid", recipient="alex@example.invalid"):
    mail = EmailMessage()
    mail["From"] = author
    mail["To"] = recipient
    mail["Date"] = "Tue, 01 Sep 2026 10:00:00 +0000"
    mail["Message-ID"] = f"<{identifier}@example.invalid>"
    return mail


class MboxTests(unittest.TestCase):
    def setUp(self):
        self.path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "synthetic.mbox"

    def write_mail(self, *messages):
        box = mailbox.mbox(self.path)
        try:
            for mail in messages:
                box.add(mail)
        finally:
            box.close()

    def test_non_mbox_file_blocks_preview_without_creating_database(self):
        self.path.write_bytes(b"From: owner@example.invalid\n\nSynthetic standalone email.")
        db = self.path.with_suffix(".sqlite")
        report = preview_import(self.path, db=db, format="mbox")
        self.assertFalse(report["ready"])
        self.assertEqual(report["errors"], [
            {"record": 1, "reason": "MBOX must start with a From envelope line"},
        ])
        self.assertFalse(db.exists())

    def test_empty_mbox_has_no_records(self):
        self.path.touch()
        self.assertEqual(list(scan_mbox(self.path)), [])

    def test_invalid_text_does_not_become_evidence_and_scanning_continues(self):
        header = (
            b"From owner@example.invalid Tue Sep  1 10:00:00 2026\n"
            b"From: owner@example.invalid\nTo: alex@example.invalid\n"
            b"Date: Tue, 01 Sep 2026 10:00:00 +0000\n"
            b"Content-Type: text/plain; charset=utf-8\n"
            b"Content-Transfer-Encoding: "
        )
        self.path.write_bytes(b"\n".join((
            header + b"8bit\n\nMeeting at 1\xff:00\n",
            header + b"base64\n\nSGVsbG8hY\n",
            header + b"8bit\n\nMeeting at 1:00\n",
        )))

        invalid_text, invalid_base64, good_mail = scan_mbox(self.path)
        self.assertEqual(invalid_text.error, "Invalid text body for declared character encoding")
        self.assertEqual(invalid_base64.error, "Invalid Base64 text body")
        self.assertIsNone(invalid_text.message)
        self.assertIsNone(invalid_base64.message)
        self.assertEqual(good_mail.message.body, "Meeting at 1:00")
        db = self.path.with_suffix(".sqlite")
        report = apply_import(self.path, db=db, format="mbox")
        self.assertEqual((report["valid"], report["invalid"], report["inserted"]), (1, 2, 0))
        self.assertFalse(db.exists())

    def test_plain_body_excludes_nested_attachments_and_encapsulated_mail(self):
        mail = email_message("outer")
        mail.set_content("Synthetic top-level body")
        mail.add_alternative("<p>HTML alternative</p>", subtype="html")
        document = EmailMessage()
        document.set_content("Synthetic attached text")
        document.add_alternative("<p>Attached HTML</p>", subtype="html")
        document["Content-Disposition"] = "attachment"
        mail.make_mixed()
        mail.attach(document)
        forwarded = email_message("forwarded")
        forwarded.set_content("Separate synthetic conversation")
        wrapper = EmailMessage()
        wrapper.set_type("message/rfc822")
        wrapper.set_payload([forwarded])
        mail.attach(wrapper)
        self.write_mail(mail)

        [record] = scan_mbox(self.path)
        self.assertEqual(record.message.body, "Synthetic top-level body")

    def test_html_body_with_text_attachment_is_still_skipped(self):
        mail = email_message("html-only")
        mail.set_content("<p>HTML only</p>", subtype="html")
        mail.add_attachment("Synthetic plain attachment", filename="notes.txt")
        self.write_mail(mail)

        [record] = scan_mbox(self.path)
        self.assertEqual(record.skipped, "No supported plain-text body")
        self.assertIsNone(record.message)
