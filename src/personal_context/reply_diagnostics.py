"""Coordinator reports grounded in complete, validated reply ratings."""

from collections import Counter

from .live_generation import MODES
from .reply_quality import ATTEMPT_STATUSES, SUPPORT_RATINGS, summarize_reviews


def _report_metadata(score):
    return {name: score[name] for name in ('version', 'split', 'packet_sha256', 'study_sha256',
                                           'reviewer_kind', 'prior_exposure', 'distinct_wordings_rated')}


def diagnose_reviews(packet, key, ratings):
    """Count missed actions and mode outcomes across all planned attempts."""
    score = summarize_reviews(packet, key, ratings)
    conditions = {}
    for condition in score['conditions']:
        by_mode = {mode: Counter(attempts=0, **dict.fromkeys(ATTEMPT_STATUSES, 0),
                                 **dict.fromkeys(SUPPORT_RATINGS, 0), task_complete=0,
                                 supported_and_complete=0) for mode in MODES}
        by_case = {
            case['case_id']: {criterion: dict(description=description, attempts=0, rated=0, completed=0)
                             for criterion, description in case['criteria'].items()}
            for case in packet['cases']
        }
        for attempt in score['attempts']:
            if attempt['condition'] != condition:
                continue
            tally = by_mode[attempt['mode']]
            tally['attempts'] += 1
            tally[attempt['status']] += 1
            rated = attempt['status'] == 'needs_review'
            completed = set()
            if rated:
                tally[attempt['support']] += 1
                tally['task_complete'] += attempt['complete']
                tally['supported_and_complete'] += attempt['support'] == 'supported' and attempt['complete']
                completed = set(ratings['ratings'][attempt['candidate_id']]['completed'])
            for criterion, counts in by_case[attempt['case_id']].items():
                counts['attempts'] += 1
                counts['rated'] += rated
                counts['completed'] += criterion in completed
        conditions[condition] = dict(by_mode={mode: dict(counts) for mode, counts in by_mode.items()},
                                     criteria_by_case=by_case)
    return dict(_report_metadata(score), conditions=conditions)


def contrast_reviews(packet, key, ratings, *, baseline, comparison):
    """Pair two conditions by case and mode and retain every attempt."""
    score = summarize_reviews(packet, key, ratings)
    if baseline == comparison or any(name not in score['conditions'] for name in (baseline, comparison)):
        raise ValueError('Choose two distinct conditions from the study')

    attempts = {
        condition: {(row['case_id'], row['mode']): row for row in score['attempts']
                    if row['condition'] == condition}
        for condition in (baseline, comparison)
    }
    outcomes = {
        (False, False): 'neither_passed', (False, True): 'gained',
        (True, False): 'lost', (True, True): 'both_passed',
    }
    by_mode = {mode: Counter(pairs=0, **dict.fromkeys(outcomes.values(), 0)) for mode in MODES}
    paired = []
    for (case_id, mode), left in attempts[baseline].items():
        right = attempts[comparison][case_id, mode]
        sides = [
            dict(status=row['status'], candidate_id=row['candidate_id'],
                 support=row.get('support'), task_complete=row.get('complete'),
                 passed=row.get('support') == 'supported' and row['complete'])
            for row in (left, right)
        ]
        transition = outcomes[sides[0]['passed'], sides[1]['passed']]
        by_mode[mode]['pairs'] += 1
        by_mode[mode][transition] += 1
        paired.append(dict(case_id=case_id, mode=mode, baseline=sides[0],
                           comparison=sides[1], transition=transition))
    total = {name: sum(count[name] for count in by_mode.values())
             for name in ('pairs', *outcomes.values())}
    return dict(_report_metadata(score), baseline=baseline, comparison=comparison,
                total=total, by_mode={mode: dict(counts) for mode, counts in by_mode.items()}, pairs=paired)
