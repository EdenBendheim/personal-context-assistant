"""Loopback-only, owner-scoped HTTP API for local draft review."""

import argparse
from contextlib import closing
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import secrets
import sqlite3
import sys
from urllib.parse import parse_qs, urlsplit

from .drafts import DraftRequest
from .imports import (MAX_REVIEW_IMPORT_BYTES, StaleImportPreview, apply_review_import,
                      preview_review_import)
from .local_model import LocalModelError
from .model_options import add_model_options,configured_provider
from .memory import nonempty
from .memory_workspace import MemoryWorkspace
from .reviews import Reviews
from .privacy import Privacy
from .store import Store


def fields(payload, required, optional=()):
    if not isinstance(payload, dict) or not set(required) <= payload.keys() or payload.keys() - set(required) - set(optional):
        raise ValueError("Missing or unknown request fields")
    return payload


class ReviewServer(HTTPServer):
    def __init__(self, db: Path, *, owner: str, port: int = 0, provider=None, initialize: bool = False):
        self.db = Path(db).resolve()
        if not self.db.is_file() and not initialize:
            raise ValueError("Import messages first or start with --initialize")
        self.owner = nonempty(owner, "Owner").casefold()
        self.provider = provider
        self.token = secrets.token_urlsafe(32)
        super().__init__(("127.0.0.1", port), Handler)
        try:
            if initialize and not self.db.is_file():
                with closing(Store(str(self.db))):
                    pass
        except BaseException:
            self.server_close()
            raise
        self.url = f"http://127.0.0.1:{self.server_port}"


class Handler(BaseHTTPRequestHandler):
    server_version = "PersonalContext"
    sys_version = ""

    def setup(self):
        super().setup()
        self.connection.settimeout(5)

    def log_message(self, format, *args):
        # Request paths can contain contact identifiers; don't log private review traffic.
        pass

    def reply(self, status, value, *, content_type="application/json; charset=utf-8", nonce=None):
        body = json.dumps(value).encode("utf-8") if content_type.startswith("application/json") else value.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        policy = "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
        if nonce:
            policy += f"; script-src 'self' 'nonce-{nonce}'; style-src 'self'; connect-src 'self'"
        self.send_header("Content-Security-Policy", policy)
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)
        self.close_connection = True

    def guard(self, *, require_token=True):
        if self.headers.get("Host") != self.server.url.removeprefix("http://"):
            self.reply(403, {"error": "Unexpected Host"})
            return False
        origin = self.headers.get("Origin")
        if origin is not None and origin != self.server.url:
            self.reply(403, {"error": "Unexpected Origin"})
            return False
        if self.headers.get("Sec-Fetch-Site") == "cross-site":
            self.reply(403, {"error": "Cross-site requests are unsupported"})
            return False
        if require_token and not secrets.compare_digest(self.headers.get("Authorization", "").encode(), f"Bearer {self.server.token}".encode()):
            self.reply(401, {"error": "Local review token required"})
            return False
        return True

    def media_type(self):
        return self.headers.get("Content-Type", "").split(";")[0].strip().lower()

    def read_body(self, content_type, max_bytes):
        if self.headers.get("Transfer-Encoding") is not None:
            raise ValueError("Transfer encoding is unsupported")
        if self.media_type() != content_type:
            raise ValueError(f"Use {content_type}")
        lengths = self.headers.get_all("Content-Length", [])
        if len(lengths) != 1 or not lengths[0].isascii() or not lengths[0].isdecimal():
            raise ValueError("A valid Content-Length is required")
        length = int(lengths[0])
        if not 0 < length <= max_bytes:
            raise ValueError(f"Request body must be between 1 and {max_bytes:,} bytes")
        payload = self.rfile.read(length)
        if len(payload) != length:
            raise ValueError("Request body is incomplete")
        return payload

    def body(self):
        payload = self.read_body("application/json", 131_072)
        try:
            return json.loads(payload)
        except (ValueError, UnicodeError):
            raise ValueError("Request body must be valid UTF-8 JSON") from None

    def import_upload(self, operation, query):
        if self.headers.get("Content-Encoding") is not None:
            raise ValueError("Compressed uploads are unsupported")
        content_type = self.media_type()
        format = {"application/x-ndjson": "jsonl", "application/mbox": "mbox",
                  "text/csv": "discord-csv"}.get(content_type)
        if format is None:
            raise ValueError("Use application/x-ndjson, application/mbox, or text/csv")
        mapping_fields = ("contact", "thread") if format == "discord-csv" else ()
        fields(query, mapping_fields)
        payload = self.read_body(content_type, MAX_REVIEW_IMPORT_BYTES)
        options = dict(db=self.server.db, owner=self.server.owner, format=format, **query)
        if operation == "preview":
            return preview_review_import(payload, **options)
        digests = self.headers.get_all("X-Import-Preview", [])
        if len(digests) != 1:
            raise ValueError("Exactly one X-Import-Preview digest is required")
        return apply_review_import(payload, expected_preview=digests[0], **options)

    def dispatch(self, method):
        assets = {"/":"index.html", "/app.js":"app.js", "/app.css":"app.css"}
        public_asset = method == "GET" and self.path in assets
        if not self.guard(require_token=not public_asset):
            return
        if public_asset:
            nonce = secrets.token_urlsafe(24)
            content = (Path(__file__).parent/"web"/assets[self.path]).read_text()
            content = content.replace("__NONCE__", nonce).replace("__TOKEN__", self.server.token)
            kind = {"/":"text/html", "/app.js":"text/javascript", "/app.css":"text/css"}[self.path]
            self.reply(200, content, content_type=kind+"; charset=utf-8", nonce=nonce)
            return
        store = None
        try:
            parsed = urlsplit(self.path)
            query = parse_qs(parsed.query, keep_blank_values=True)
            if any(len(values) != 1 for values in query.values()):
                raise ValueError("Repeated query parameters are unsupported")
            query = {key:values[0] for key,values in query.items()}
            if not self.server.db.is_file():
                raise ValueError("Local database no longer exists")
            path = parsed.path.strip("/").split("/")
            if path[:2] == ["api", "import"]:
                if method == "POST" and path[2:] in (["preview"], ["apply"]):
                    self.reply(200, self.import_upload(path[2], query))
                else:
                    self.reply(404, {"error": "Unknown route"})
                return
            store = Store(str(self.server.db))
            reviews = Reviews(store)
            owner = self.server.owner
            if method == "GET" and path == ["api", "config"]:
                fields(query, ())
                result = dict(drafting="generative" if self.server.provider is not None else "extractive",
                    provider=type(self.server.provider).__name__ if self.server.provider is not None else "ExtractiveProvider",
                    configuration=self.server.provider.describe() if hasattr(self.server.provider,"describe") else {},
                    sending_available=False, import_max_bytes=MAX_REVIEW_IMPORT_BYTES)
            elif method == "GET" and path == ["api", "contacts"]:
                fields(query, ())
                rows = store.connection.execute("""WITH raw AS (
                    SELECT recipient AS contact, timestamp FROM messages WHERE author = ?
                    UNION ALL SELECT author AS contact, timestamp FROM messages WHERE recipient = ?),
                    known AS (SELECT contact FROM raw UNION SELECT contact FROM draft_reviews WHERE owner = ?
                              UNION SELECT contact FROM memory_items WHERE owner = ?)
                    SELECT known.contact, COUNT(raw.timestamp) AS messages, MAX(raw.timestamp) AS last_message
                    FROM known LEFT JOIN raw ON raw.contact = known.contact
                    WHERE known.contact != ? GROUP BY known.contact ORDER BY known.contact""",
                    (owner, owner, owner, owner, owner))
                result = dict(owner=owner, contacts=[dict(row) for row in rows])
            elif method == "GET" and path == ["api", "privacy"]:
                fields(query, ("contact",))
                result = Privacy(store).preview(owner=owner, **query)
            elif method == "POST" and path == ["api", "privacy", "remove"]:
                fields(query, ())
                payload = fields(self.body(), ("contact", "expected_plan_sha256", "confirm"))
                result = Privacy(store).apply(owner=owner, **payload)
            elif method == "GET" and path in (["api", "reviews"], ["api", "summary"]):
                fields(query, ("contact",))
                result = (reviews.list if path[1] == "reviews" else reviews.summary)(owner=owner, **query)
            elif method == "GET" and path == ["api", "reviews", "page"]:
                fields(query, ("contact",), ("limit", "cursor"))
                if "limit" in query:
                    try:
                        query["limit"] = int(query["limit"])
                    except ValueError:
                        raise ValueError("Page limit must be an integer between 1 and 100") from None
                result = reviews.page(owner=owner, **query)
            elif method == "GET" and len(path) == 3 and path[:2] == ["api", "reviews"]:
                fields(query, ())
                result = reviews.get(path[2], owner=owner)
                result["feedback"] = reviews.feedback_history(path[2], owner=owner)
            elif method == "GET" and len(path) == 4 and path[:2] == ["api", "reviews"] and path[3] == "history":
                fields(query, ())
                result = reviews.history(path[2], owner=owner)
            elif method == 'GET' and len(path) == 4 and path[:2] == ['api', 'reviews'] and path[3] == 'current':
                fields(query, ())
                result = reviews.get(path[2], owner=owner)
            elif method == 'GET' and len(path) == 4 and path[:2] == ['api', 'reviews'] and path[3] == 'state':
                fields(query, ())
                current = reviews.get(path[2], owner=owner)
                result = {key: current[key] for key in ('review_id', 'revision', 'context_current')}
            elif (method == 'GET' and len(path) == 5 and path[:2] == ['api', 'reviews']
                    and path[3:] in (['history', 'page'], ['feedback', 'page'])):
                fields(query, (), ('limit', 'cursor'))
                for field in ('limit', 'cursor'):
                    if field in query and (field == 'limit' or path[3] == 'history'):
                        try:
                            query[field] = int(query[field])
                        except ValueError:
                            raise ValueError('Page limit and wording revision cursor must be integers') from None
                result = (reviews.history_page if path[3] == 'history' else reviews.feedback_page)(path[2], owner=owner, **query)
            elif method == "POST" and path == ["api", "reviews"]:
                fields(query, ())
                payload = fields(self.body(), ("contact", "before", "query"), ("mode", "limit", 'current_message', 'intent'))
                result = reviews.create(DraftRequest(owner=owner, **payload), provider=self.server.provider)
            elif method == "POST" and len(path) == 4 and path[:2] == ["api", "reviews"]:
                fields(query, ())
                if path[3] == "edit":
                    payload = fields(self.body(), ("expected_revision", "text"))
                    result = reviews.edit(path[2], owner=owner, **payload)
                elif path[3] == "feedback":
                    payload = fields(self.body(), ("expected_revision", "decision"), ("retrieval", "style", "notes", "support"))
                    result = reviews.feedback(path[2], owner=owner, **payload)
                else:
                    self.reply(404, {"error": "Unknown route"})
                    return
            elif method == "GET" and path == ["api", "memory"]:
                fields(query, ("contact", "before"))
                result = MemoryWorkspace(store, owner=owner).list(**query)
            elif method == 'GET' and path == ['api', 'memory', 'page']:
                fields(query, ('contact', 'before'), ('limit', 'cursor'))
                if 'limit' in query:
                    try:
                        query['limit'] = int(query['limit'])
                    except ValueError:
                        raise ValueError('Page limit must be an integer between 1 and 100') from None
                result = MemoryWorkspace(store, owner=owner).page(**query)
            elif method == "GET" and len(path) == 3 and path[:2] == ["api", "memory"]:
                fields(query, (), ("before",))
                result = MemoryWorkspace(store, owner=owner).get(path[2], **query)
            elif method == 'GET' and len(path) == 4 and path[:2] == ['api', 'memory'] and path[3] == 'current':
                fields(query, (), ('before',))
                result = MemoryWorkspace(store, owner=owner).get(path[2], include_history=False, **query)
            elif (method == 'GET' and len(path) == 5 and path[:2] == ['api', 'memory']
                    and path[3:] == ['history', 'page']):
                fields(query, (), ('limit', 'cursor'))
                for field in ('limit', 'cursor'):
                    if field in query:
                        try:
                            query[field] = int(query[field])
                        except ValueError:
                            raise ValueError('Page limits and revision cursors must be integers') from None
                result = MemoryWorkspace(store, owner=owner).history_page(path[2], **query)
            elif method == "POST" and path == ["api", "memory"]:
                fields(query, ())
                payload = fields(self.body(), ("contact", "kind", "text", "sources", "reason"))
                result = MemoryWorkspace(store, owner=owner).create(**payload)
            elif method == "POST" and len(path) == 4 and path[:2] == ["api", "memory"]:
                fields(query, ())
                memory = MemoryWorkspace(store, owner=owner)
                if path[3] == "edit":
                    payload = fields(self.body(), ("expected_revision", "text", "sources", "reason"))
                    result = memory.revise(path[2], **payload)
                elif path[3] == "withdraw":
                    payload = fields(self.body(), ("expected_revision", "reason"))
                    result = memory.withdraw(path[2], **payload)
                else:
                    self.reply(404, {"error": "Unknown route"})
                    return
            else:
                self.reply(404, {"error": "Unknown route"})
                return
            self.reply(200, result)
        except LocalModelError as exc:
            self.reply(503, {"error": str(exc)})
        except StaleImportPreview as exc:
            self.reply(409, {"error": str(exc)})
        except TimeoutError:
            self.reply(408, {"error": "Request body timed out"})
        except (ValueError, TypeError) as exc:
            message = str(exc) if isinstance(exc, ValueError) else "Invalid request field type"
            self.reply(409 if message.startswith(("Stale", "Context changed")) else 400, {"error": message})
        except sqlite3.Error:
            self.reply(500, {"error": "Local database operation failed"})
        finally:
            if store is not None:
                store.close()

    def do_GET(self):
        self.dispatch("GET")

    def do_POST(self):
        self.dispatch("POST")

    def do_OPTIONS(self):
        self.reply(405, {"error": "Cross-origin access is unsupported"})


def main():
    parser = argparse.ArgumentParser(description="Serve a private local draft review interface")
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--owner", required=True)
    parser.add_argument("--initialize", action="store_true", help="Create an empty database if needed")
    parser.add_argument("--port", type=int, default=8765, help="Loopback port; 0 chooses an available port")
    add_model_options(parser)
    args = parser.parse_args()
    try:
        server = ReviewServer(args.db, owner=args.owner, port=args.port, provider=configured_provider(args),
                              initialize=args.initialize)
    except (ValueError, OSError, OverflowError, sqlite3.Error) as exc:
        parser.error(str(exc))
    print(f"Open local review: {server.url}\nAPI bearer token: {server.token}", file=sys.stderr, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
