"""Serve a disposable browser workspace populated with invented messages."""

from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from .messages import read_jsonl
from .review_server import ReviewServer
from .store import Store


def main():
    fixture = Path(__file__).resolve().parents[2] / "examples" / "synthetic.jsonl"
    with TemporaryDirectory(prefix="context-review-demo-") as directory:
        db = Path(directory) / "demo.sqlite"
        with closing(Store(str(db))) as store:
            store.ingest(read_jsonl(fixture))

        with ReviewServer(db, owner="owner@example.invalid") as server:
            print(server.url, flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass


if __name__ == "__main__":
    main()
