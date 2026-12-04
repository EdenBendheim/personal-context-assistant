from contextlib import closing
from http.client import HTTPConnection
import json
from pathlib import Path
import tempfile
from threading import Thread
import unittest

from personal_context.imports import MAX_REVIEW_IMPORT_BYTES
from personal_context.review_server import ReviewServer

from test_review_import import CONTACT, OWNER, mbox_mail, message


class ReviewImportServerTests(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.db = Path(folder) / "review.sqlite"
        self.server = self.enterContext(ReviewServer(self.db, owner=OWNER, initialize=True))
        thread = Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.shutdown)

    def request(self, path, payload=None, **headers):
        request_headers = {"Authorization": f"Bearer {self.server.token}"}
        if payload is not None:
            request_headers["Content-Type"] = "application/x-ndjson"
        request_headers.update(headers)
        with closing(HTTPConnection("127.0.0.1", self.server.server_port, timeout=2)) as client:
            client.request("GET" if payload is None else "POST", path, body=payload, headers=request_headers)
            response = client.getresponse()
            self.assertEqual(response.getheader("Cache-Control"), "no-store")
            return response.status, json.loads(response.read())

    def test_preview_requires_local_authenticated_upload_and_bounded_raw_jsonl(self):
        route = "/api/import/preview"
        payload = message("first")
        original = self.db.read_bytes()
        for headers, code in [
            ({"Authorization": ""}, 401),
            ({"Origin": "https://other.invalid"}, 403),
            ({"Host": "other.invalid"}, 403),
            ({"Sec-Fetch-Site": "cross-site"}, 403),
            ({"Content-Type": "application/json"}, 400),
            ({"Content-Encoding": "gzip"}, 400),
            ({"Content-Length": str(MAX_REVIEW_IMPORT_BYTES + 1)}, 400),
            ({"Transfer-Encoding": "chunked"}, 400),
        ]:
            with self.subTest(headers=headers):
                self.assertEqual(self.request(route, payload, **headers)[0], code)
        self.assertEqual(self.request(route + "?owner=other", payload)[0], 400)
        self.assertEqual(self.request("/api/import/unknown", payload)[0], 404)
        status, report = self.request(route, payload + b"\n{bad\xff}")
        self.assertEqual(status, 200)
        self.assertEqual(report["errors"], [{"record": 2, "reason": "Invalid UTF-8"}])
        self.assertEqual(self.db.read_bytes(), original)

    def test_apply_uses_review_owner_and_rejects_stale_or_missing_digest(self):
        payload = message("first")
        apply = "/api/import/apply"
        status, report = self.request("/api/import/preview", payload)
        self.assertEqual(status, 200)
        self.assertEqual(report["would_insert"], 1)
        self.assertEqual(report["candidate_sample"][0]["id"], "first")
        self.assertEqual(self.request(apply, payload)[0], 400)
        header = {"X-Import-Preview": report["preview_sha256"]}
        self.assertEqual(self.request(apply, message("second"), **header)[0], 409)
        unrelated = message("unrelated", author=CONTACT, recipient="foreign@example.invalid")
        self.assertEqual(self.request(apply, b"\n".join([payload, unrelated]), **header)[0], 409)
        status, contacts = self.request("/api/contacts")
        self.assertEqual((status, contacts["contacts"]), (200, []))
        status, result = self.request(apply, payload, **header)
        self.assertEqual((status, result["inserted"]), (200, 1))
        self.assertEqual(self.request(apply, payload, **header)[0], 409)
        self.assertEqual(self.request("/api/contacts")[1]["contacts"][0]["contact"], CONTACT)

    def test_mbox_media_type_selects_scoped_parser_for_preview_and_apply(self):
        payload = b"".join([
            mbox_mail("inbound", author=CONTACT, recipients=OWNER),
            mbox_mail("unrelated", author=CONTACT, recipients="other@example.invalid"),
        ])
        preview, apply = "/api/import/preview", "/api/import/apply"
        headers = {"Content-Type": "application/mbox"}
        original = self.db.read_bytes()
        status, result = self.request(preview, payload, **headers)
        self.assertEqual((status, result["format"], result["would_insert"]), (200, "mbox", 1))
        self.assertEqual(result["skip_reasons"], {"Message does not involve the review owner": 1})
        self.assertEqual([row["author"] for row in result["candidate_sample"]], [CONTACT])
        self.assertEqual(self.db.read_bytes(), original)
        digest = {"X-Import-Preview": result["preview_sha256"]}
        self.assertEqual(self.request(apply, payload, **digest)[0], 409)
        status, result = self.request(apply, payload, **headers, **digest)
        self.assertEqual((status, result["inserted"]), (200, 1))
        self.assertEqual(self.request("/api/contacts")[1]["contacts"][0]["contact"], CONTACT)

    def test_imported_history_produces_a_cited_draft_and_later_import_stales_it(self):
        export = Path(__file__).resolve().parents[1] / "examples" / "synthetic.jsonl"
        payload = export.read_bytes()
        preview_path, apply_path = "/api/import/preview", "/api/import/apply"

        def import_messages(content, count):
            status, preview = self.request(preview_path, content)
            self.assertEqual((status, preview["would_insert"]), (200, count))
            status, result = self.request(apply_path, content, **{"X-Import-Preview": preview["preview_sha256"]})
            self.assertEqual((status, result["inserted"]), (200, count))

        import_messages(payload, 5)
        draft_request = {"contact": "alex@example.invalid", "query": "Thursday demo",
                         "before": "2026-09-04T00:00:00Z", "mode": "context"}
        status, review = self.request("/api/reviews", json.dumps(draft_request).encode(),
                                      **{"Content-Type": "application/json"})
        self.assertEqual(status, 200)
        path = f"/api/reviews/{review['review_id']}/current"
        self.assertTrue(review["context_current"])
        packet = review["original"]["packet"]
        evidence = [item["text"] for item in packet["evidence"]]
        self.assertTrue(any("Thursday works" in item for item in evidence))
        self.assertFalse(any("October" in item or "after class" in item for item in evidence))

        import_messages(message("late", author="alex@example.invalid", recipient=OWNER,
                                timestamp="2026-09-03T11:00:00Z",
                                body="Please include Thursday demo and benchmark results."), 1)
        status, reopened = self.request(path)
        self.assertEqual(status, 200)
        self.assertFalse(reopened["context_current"])
        self.assertEqual(reopened["original"], review["original"])
        duplicate_status, duplicate = self.request(preview_path, payload)
        self.assertEqual((duplicate_status, duplicate["would_insert"], duplicate["duplicates"]), (200, 0, 5))

    def test_discord_csv_uses_launch_owner_and_rejects_changed_or_missing_mapping(self):
        payload = b'ID,Timestamp,Contents\n1,2026-09-01 12:00:00,Synthetic Thursday meetup\n'
        preview = "/api/import/preview"
        csv_headers = {"Content-Type": "text/csv"}
        query = f"?contact={CONTACT}&thread=channel-1"
        for invalid in ("", "?thread=channel-1", query + f"&owner={OWNER}", query + "&thread=collision"):
            self.assertEqual(self.request(preview + invalid, payload, **csv_headers)[0], 400)
        original = self.db.read_bytes()
        status, report = self.request(preview + query, payload, **csv_headers)
        self.assertEqual((status, report["format"], report["would_insert"]), (200, "discord-csv", 1))
        self.assertEqual([(row["author"], row["recipient"], row["thread"]) for row in report["candidate_sample"]],
                         [(OWNER, CONTACT, "channel-1")])
        self.assertEqual(self.db.read_bytes(), original)
        headers = csv_headers | {"X-Import-Preview": report["preview_sha256"]}
        self.assertEqual(self.request("/api/import/apply" + query.replace("channel-1", "channel-2"),
                                      payload, **headers)[0], 409)
        status, report = self.request("/api/import/apply" + query, payload, **headers)
        self.assertEqual((status, report["inserted"]), (200, 1))
        self.assertEqual(self.request("/api/contacts")[1]["contacts"][0]["contact"], CONTACT)

    def test_mbox_demo_produces_cited_review_with_only_owner_history(self):
        fixture = Path(__file__).resolve().parents[1] / "examples" / "synthetic-mail.mbox.example"
        payload = fixture.read_bytes()
        headers = {"Content-Type": "application/mbox"}
        status, preview = self.request("/api/import/preview", payload, **headers)
        self.assertEqual((status, preview["would_insert"], preview["skipped"]), (200, 3, 3))
        status, applied = self.request("/api/import/apply", payload, **headers,
                                       **{"X-Import-Preview": preview["preview_sha256"]})
        self.assertEqual((status, applied["inserted"]), (200, 3))
        _, result = self.request("/api/contacts")
        self.assertEqual([(item["contact"], item["messages"]) for item in result["contacts"]], [
            ("alex@example.invalid", 2), ("riley@example.invalid", 1),
        ])

        draft = dict(contact="alex@example.invalid", before="2026-09-02T00:00:00Z",
                     query="Thursday demo", mode="context")
        status, review = self.request("/api/reviews", json.dumps(draft).encode(),
                                      **{"Content-Type": "application/json"})
        self.assertEqual(status, 200)
        self.assertEqual({item["text"] for item in review["original"]["packet"]["evidence"]}, {
            "I can bring the demo Thursday.", "Thursday works. Can you include the retrieval example?",
        })

        _, replay = self.request("/api/import/preview", payload, **headers)
        self.assertEqual((replay["would_insert"], replay["duplicates"], replay["skipped"]), (0, 3, 3))

    def test_discord_demo_cites_the_mapped_conversation_only(self):
        payload = (Path(__file__).resolve().parents[1] / "examples" / "synthetic-discord.csv").read_bytes()
        query = "?contact=alex@example.invalid&thread=demo-channel"
        headers = {"Content-Type": "text/csv"}
        status, preview = self.request("/api/import/preview" + query, payload, **headers)
        self.assertEqual((status, preview["would_insert"], preview["skipped"]), (200, 2, 1))
        status, applied = self.request("/api/import/apply" + query, payload,
                                       **(headers | {"X-Import-Preview": preview["preview_sha256"]}))
        self.assertEqual((status, applied["inserted"]), (200, 2))
        receipt = self.request("/api/import/preview" + query, payload, **headers)[1]
        self.assertEqual((receipt["would_insert"], receipt["duplicates"]), (0, 2))

        draft = dict(contact="alex@example.invalid", before="2026-09-02T00:00:00Z",
                     query="Thursday demo", mode="context")
        status, review = self.request("/api/reviews", json.dumps(draft).encode(),
                                      **{"Content-Type": "application/json"})
        self.assertEqual(status, 200)
        evidence = review["original"]["packet"]["evidence"]
        self.assertEqual(len(evidence), 2)
        self.assertTrue(any("start with the example" in item["text"] for item in evidence))
        self.assertTrue(all(item["provenance"]["source"] == "discord" for item in evidence))
