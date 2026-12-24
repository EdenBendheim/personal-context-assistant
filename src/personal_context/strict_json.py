"""Shared helpers for bounded JSON input with unique object fields."""

import json
from pathlib import Path


class DuplicateJSONField(ValueError):
    pass


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJSONField
        result[key] = value
    return result


def read_bounded(path, limit, label):
    with Path(path).open("rb") as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise ValueError(f"{label} exceeds {limit:,} bytes")
    return raw


def load_unique_json(raw, label):
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
    except DuplicateJSONField:
        raise ValueError(f"{label} contains a repeated JSON field") from None
    except (json.JSONDecodeError, UnicodeDecodeError, RecursionError):
        raise ValueError(f"{label} contains invalid JSON") from None
