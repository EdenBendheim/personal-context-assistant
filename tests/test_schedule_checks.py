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
        source = [{'label': 1, 'quote': 'Demo at 14:00 GMT-04:00. Call at 15:00 GMT.'}]
        draft = 'Demo at 2 pm UTC-04:00. Could we call at 3 pm UTC or at 2 pm PST?'
        self.assertEqual([{'segment': 1, 'unmatched': [{'kind': 'time', 'text': '2 pm PST'}]}],
                         schedule_checks([{'text': draft, 'citation_labels': [1]}], source))

    def test_ambiguous_zone_labels_are_compared_as_written(self):
        source = [{'label': 1, 'quote': 'Start at 14:00 CST.'}]
        draft = 'Start at 2 pm CST or at 2 pm UTC-06:00?'
        self.assertEqual([{'segment': 1, 'unmatched': [{'kind': 'time', 'text': '2 pm UTC-06:00'}]}],
                         schedule_checks([{'text': draft, 'citation_labels': [1]}], source))

    def test_added_or_dropped_zone_needs_review(self):
        source = [{'label': 1, 'quote': 'Start 14:00 UTC. End at 15:00.'}]
        draft = 'Start 2 pm and end at 3 pm UTC.'
        self.assertEqual([{'segment': 1, 'unmatched': [
            {'kind': 'time', 'text': '2 pm'}, {'kind': 'time', 'text': '3 pm UTC'}]}],
            schedule_checks([{'text': draft, 'citation_labels': [1]}], source))

    def test_ignores_identifiers_and_unrecognized_formats(self):
        sample = 'v2026-09-03 issue-17:00 2026-02-30 17:65 0pm UTC+02:00 2026-09-03T17:00:00'
        self.assertEqual([], schedule_checks([{'text': sample, 'citation_labels': []}], []))

    def test_flags_a_swapped_pair_even_when_each_value_appears_in_the_quote(self):
        source = [{'label': 1, 'quote': 'Demo 2026-09-03 at 14:00 UTC. Call 2026-09-04 at 16:00 UTC.'}]
        draft = 'Demo 2026-09-03 at 4 pm UTC. Call 2026-09-04 4 pm UTC.'
        self.assertEqual([{'segment': 1, 'unmatched': [
            {'kind': 'date_time', 'text': '2026-09-03 at 4 pm UTC'}]}],
            schedule_checks([{'text': draft, 'citation_labels': [1]}], source))

    def test_separate_citations_do_not_support_a_pair_or_duplicate_a_missing_clock(self):
        sources = [{'label': 1, 'quote': 'The demo is on 2026-09-03.'},
                   {'label': 2, 'quote': 'Call me at 14:00.'}]
        draft = 'Demo 2026-09-03 at 2 pm. Or 2026-09-03 at 3 pm?'
        self.assertEqual([{'segment': 1, 'unmatched': [
            {'kind': 'time', 'text': '3 pm'}, {'kind': 'date_time', 'text': '2026-09-03 at 2 pm.'}]}],
            schedule_checks([{'text': draft, 'citation_labels': [1, 2]}], sources))

    def test_clock_first_phrases_match_by_date_and_time_in_either_order(self):
        sources = [{'label': 1, 'quote': 'Demo 2026-09-03 at 14:00 UTC. Recap at 16:00 UTC on 2026-09-04.'}]
        draft = 'Demo 2 pm UTC on 2026-09-03. Recap 2026-09-04 at 4 pm UTC.'
        self.assertEqual([], schedule_checks([{'text': draft, 'citation_labels': [1]}], sources))
        swapped = 'The demo is at 4 pm UTC on 2026-09-03.'
        self.assertEqual([{'segment': 1, 'unmatched': [
            {'kind': 'date_time', 'text': '4 pm UTC on 2026-09-03'}]}],
            schedule_checks([{'text': swapped, 'citation_labels': [1]}], sources))

    def test_explicit_timestamps_match_their_written_calendar_date_clock_and_offset(self):
        sources = [{'label': 1, 'quote': 'Demo 2026-09-03T14:00:00Z. Recap 2026-09-04T16:00-04:00.'}]
        wording = 'Demo 2 pm UTC on 2026-09-03. Recap 2026-09-04 at 4 pm GMT-04:00.'
        self.assertEqual([], schedule_checks([{'text': wording, 'citation_labels': [1]}], sources))
        changed = 'Demo 2026-09-03T14:00:03Z.'
        self.assertEqual([{'segment': 1, 'unmatched': [{'kind': 'time', 'text': '14:00:03Z'}]}],
                         schedule_checks([{'text': changed, 'citation_labels': [1]}], sources))

    def test_bad_timestamps_and_unknown_offsets_have_distinct_handling(self):
        invalid = '2026-02-30T12:00Z 2026-09-03T24:00Z 2026-09-03T12:00+18:00 v2026-09-03T12:00Z'
        self.assertEqual([], schedule_checks([{'text': invalid, 'citation_labels': []}], []))
        sources = [{'label': 1, 'quote': 'Demo 2026-09-03T14:00-00:00.'}]
        self.assertEqual([{'segment': 1, 'unmatched': [{'kind': 'time', 'text': '2 pm UTC'}]}],
            schedule_checks([{'text': 'Demo 2026-09-03 at 2 pm UTC.', 'citation_labels': [1]}], sources))
