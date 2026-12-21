"""Find explicit date and time values for a human citation check."""

from datetime import date
import re


_ISO_DATE = r'[0-9]{4}-[0-9]{2}-[0-9]{2}'
_OFFSET = r'[+-][0-9]{2}:[0-9]{2}'
_SCHEDULE = re.compile(
    r'(?<![\w:/+-])(?:'
    rf'(?P<stamp_day>{_ISO_DATE})T(?P<stamp_clock>[0-9]{{2}}:[0-9]{{2}}(?::[0-9]{{2}})?)(?P<stamp_zone>Z|{_OFFSET})'
    rf'|(?P<date>{_ISO_DATE})'
    r'|(?:(?P<h12>[0-9]{1,2})(?::(?P<m12>[0-9]{2}))?[ \t]*(?P<period>[ap]\.?m\.?)'
    r'|(?P<h24>[0-9]{1,2}):(?P<m24>[0-9]{2})'
    rf')(?:[ \t]+(?P<zone>(?:UTC|GMT)(?:{_OFFSET}|(?![+-]))'
    r'|EST|EDT|CST|CDT|MST|MDT|PST|PDT))?'
    r')(?![\w:/-])',
    re.IGNORECASE,
)
_DATE_TIME_GAP = re.compile(r'[ \t]+(?:at[ \t]+)?', re.IGNORECASE)
_TIME_DATE_GAP = re.compile(r'[ \t]+on[ \t]+', re.IGNORECASE)


def _zone_key(zone):
    if zone is None:
        return None
    zone = zone.upper()
    if zone in ('GMT', 'UTC'):
        return 0
    if len(zone) == 3:
        return zone
    return _offset_minutes(zone[3:])


def _offset_minutes(offset):
    hours, minutes = map(int, offset[1:].split(':'))
    if minutes >= 60 or hours * 60 + minutes > 14 * 60:
        raise ValueError('Invalid UTC offset')
    return (hours * 60 + minutes) * (-1 if offset[0] == '-' else 1)


def _schedule_values(text):
    for match in _SCHEDULE.finditer(text):
        if match['stamp_day']:
            try:
                day = date.fromisoformat(match['stamp_day'])
                raw_zone = match['stamp_zone'].upper()
                zone = 0 if raw_zone == 'Z' else _offset_minutes(raw_zone)
                if raw_zone == '-00:00':
                    zone = raw_zone
                hour, minute, *seconds = map(int, match['stamp_clock'].split(':'))
                second = seconds[0] if seconds else 0
            except ValueError:
                continue
            if hour < 24 and minute < 60 and second < 60:
                yield ('date', day), match.span('stamp_day')
                yield ('time', hour * 3600 + minute * 60 + second, zone), (match.start('stamp_clock'), match.end())
            continue
        if match['date']:
            try:
                value = date.fromisoformat(match['date'])
            except ValueError:
                continue
            yield ('date', value), match.span()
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
        try:
            zone = _zone_key(match['zone'])
        except ValueError:
            continue
        yield ('time', hour * 3600 + minute * 60, zone), match.span()


def _date_time_pairs(text, values):
    for (first, (start, left_end)), (second, (right_start, end)) in zip(values, values[1:]):
        gap = text[left_end:right_start]
        if first[0] == 'date' and second[0] == 'time' and (gap.upper() == 'T' or _DATE_TIME_GAP.fullmatch(gap)):
            yield ('date_time', first, second), (start, end)
        if first[0] == 'time' and second[0] == 'date' and _TIME_DATE_GAP.fullmatch(gap):
            yield ('date_time', second, first), (start, end)


def _quote_values(text):
    values = list(_schedule_values(text))
    return {value for value, _ in values} | {pair for pair, _ in _date_time_pairs(text, values)}


def schedule_checks(segments, citations):
    """List explicit values absent from each segment's own literal quotes."""
    values_by_label = {
        citation['label']: _quote_values(citation['quote'])
        for citation in citations
    }
    checks = []
    for position, segment in enumerate(segments, start=1):
        cited = set().union(*(values_by_label[label] for label in segment['citation_labels']))
        seen = cited.copy()
        wording = segment['text']
        values = list(_schedule_values(wording))
        unmatched = []
        for value, (start, end) in values:
            if value not in seen:
                unmatched.append(dict(kind=value[0], text=wording[start:end]))
                seen.add(value)
        for pair, (start, end) in _date_time_pairs(wording, values):
            _, day, clock = pair
            if pair not in seen and day in cited and clock in cited:
                unmatched.append(dict(kind=pair[0], text=wording[start:end]))
                seen.add(pair)
        if unmatched:
            checks.append(dict(segment=position, unmatched=unmatched))
    return checks
