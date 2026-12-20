from contextlib import closing
import unittest

from personal_context.drafts import CitedQuote, DraftEngine, DraftRequest
from personal_context.generation import GeneratedProposal, GeneratedSegment, generate
from personal_context.schedule_checks import schedule_checks
from personal_context.store import Store
from test_drafts import BEFORE, CONTACT, OWNER, message
from test_generation import Provider


class ScheduleCheckTests(unittest.TestCase):
    def test_matches_local_clock_notation_and_reports_unmatched_values_once(self):
        checks = schedule_checks(
            [{'text': 'At 12 a.m., 12pm, 5:30 p.m. and 9:20. Later, 9:20 am, on 2026-12-14.',
              'citation_labels': [1]}],
            [{'label': 1, 'quote': 'Times 00:00, 12:00, 17:30.'}],
        )
        self.assertEqual([{'segment': 1, 'unmatched': [
            {'kind': 'time', 'text': '9:20'}, {'kind': 'date', 'text': '2026-12-14'}]}], checks)

    def test_checks_question_segments_against_their_own_quotes(self):
        with closing(Store()) as store:
            store.ingest([message(body='Demo on 2026-09-03 at 14:00. The second demo is at 15:00.')])
            engine = DraftEngine(store)
            proposal = GeneratedProposal((
                GeneratedSegment('The demo is on 2026-09-03 at 2 pm.', 'fact',
                                 (CitedQuote('message-1', 'Demo on 2026-09-03 at 14:00.'),)),
                GeneratedSegment('Can you confirm 2 pm or 3 pm?', 'question',
                                 (CitedQuote('message-1', 'second demo is at 15:00.'),)),
            ))
            result = generate(engine, DraftRequest(OWNER, CONTACT, BEFORE, 'demo'), Provider(proposal))
        self.assertEqual('needs_review', result['status'])
        self.assertTrue(result['support_review_required'])
        self.assertEqual([{'segment': 2, 'unmatched': [{'kind': 'time', 'text': '2 pm'}]}],
                         result['schedule_checks'])

    def test_matching_clock_requires_the_same_explicit_zone(self):
        source = [{'label': 1, 'quote': 'Demo at 14:00 EDT. Call at 15:00 GMT.'}]
        draft = 'Demo at 2 pm UTC-04:00. Could we call at 3 pm UTC or at 2 pm PST?'
        self.assertEqual([{'segment': 1, 'unmatched': [{'kind': 'time', 'text': '2 pm PST'}]}],
                         schedule_checks([{'text': draft, 'citation_labels': [1]}], source))

    def test_added_or_dropped_zone_needs_review(self):
        source = [{'label': 1, 'quote': 'Start 14:00 UTC. End at 15:00.'}]
        draft = 'Start 2 pm and end at 3 pm UTC.'
        self.assertEqual([{'segment': 1, 'unmatched': [
            {'kind': 'time', 'text': '2 pm'}, {'kind': 'time', 'text': '3 pm UTC'}]}],
            schedule_checks([{'text': draft, 'citation_labels': [1]}], source))

    def test_ignores_identifiers_and_unrecognized_formats(self):
        sample = 'v2026-09-03 issue-17:00 2026-02-30 17:65 0pm 2026-09-03T17:00:00'
        self.assertEqual([], schedule_checks([{'text': sample, 'citation_labels': []}], []))
