"""Shared JSON object hook that rejects repeated field names."""


class DuplicateJSONField(ValueError):
    pass


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJSONField
        result[key] = value
    return result
