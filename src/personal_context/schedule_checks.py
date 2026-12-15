"""Find explicit date and time values for a human citation check."""

from datetime import date
import re


_SCHEDULE = re.compile(
    r'(?<![\w:/-])(?:'
    r'(?P<date>[0-9]{4}-[0-9]{2}-[0-9]{2})'
    r'|(?P<h12>[0-9]{1,2})(?::(?P<m12>[0-9]{2}))?[ \t]*(?P<period>[ap]\.?m\.?)'
    r'|(?P<h24>[0-9]{1,2}):(?P<m24>[0-9]{2})'
    r')(?![\w:/-])',
    re.IGNORECASE,
)


def _schedule_values(text):
    for match in _SCHEDULE.finditer(text):
        literal = match.group()
        if match['date']:
            try:
                value = date.fromisoformat(literal)
            except ValueError:
                continue
            yield ('date', value), literal
            continue
        if match['period']:
            hour, minute = int(match['h12']), int(match['m12'] or 0)
            if not 1 <= hour <= 12 or minute >= 60:
                continue
            hour = hour % 12 + (12 if match['period'][0].lower() == 'p' else 0)
        else:
            hour, minute = int(match['h24']), int(match['m24'])
            if hour >= 24 or minute >= 60:
                continue
        yield ('time', hour * 60 + minute), literal


def schedule_checks(segments, citations):
    """List explicit values absent from each segment's own literal quotes."""
    values_by_label = {
        citation['label']: {value for value, _ in _schedule_values(citation['quote'])}
        for citation in citations
    }
    checks = []
    for position, segment in enumerate(segments, start=1):
        seen = set().union(*(values_by_label[label] for label in segment['citation_labels']))
        unmatched = []
        for value, literal in _schedule_values(segment['text']):
            if value not in seen:
                unmatched.append(dict(kind=value[0], text=literal))
                seen.add(value)
        if unmatched:
            checks.append(dict(segment=position, unmatched=unmatched))
    return checks
