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
