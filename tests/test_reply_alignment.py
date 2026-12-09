from copy import deepcopy
import unittest

import test_reply_quality as fixtures
from personal_context.frozen_retrieval import digest
from personal_context.reply_quality import compare_reviews, prepare_reviews


class ReplyAlignmentTests(unittest.TestCase):
    def setUp(self):
        fixture = fixtures.ReplyQualityTests()
        fixture.setUp()
        self.packet, self.key = fixture.prepare()
        self.left = fixture.ratings(self.packet, self.key)
        self.right_packet, self.right_key = prepare_reviews(fixture.inputs, fixture.study, fixture.criteria, seed=29)
        self.right = fixture.ratings(self.right_packet, self.right_key)

    def compare(self):
        return compare_reviews(self.packet, self.key, self.left, self.right,
                               right_packet=self.right_packet, right_key=self.right_key)

    def test_matches_exact_wording_after_shuffle_with_both_original_ids(self):
        case, right_case = self.packet['cases'][0], self.right_packet['cases'][0]
        original_ids = {candidate['wording']: candidate['id'] for candidate in case['candidates']}
        moved = next(candidate for candidate in right_case['candidates']
                     if candidate['id'] != original_ids[candidate['wording']])
        self.right['ratings'][moved['id']].update(support='uncertain', note='Scripted changed judgment.')
        result = self.compare()
        self.assertEqual(self.key['packet_sha256'], result['packet_sha256'])
        self.assertEqual(self.right_key['packet_sha256'], result['second_packet_sha256'])
        self.assertEqual(1, len(result['disagreements']))
        row = result['disagreements'][0]
        self.assertEqual(moved['id'], row['right_candidate_id'])
        self.assertEqual(original_ids[moved['wording']], row['candidate_id'])
        self.assertNotEqual(result['packet_sha256'], result['second_packet_sha256'])

    def test_tallies_criteria_by_case_once_per_wording_and_flags_outcome_changes(self):
        case, right_case = self.packet['cases'][0], self.right_packet['cases'][0]
        first, second = case['candidates'][:2]
        right_by_wording = {row['wording']: row['id'] for row in right_case['candidates']}
        left_miss, right_miss = list(case['criteria'])[:2]
        self.left['ratings'][first['id']]['completed'].remove(left_miss)
        self.right['ratings'][right_by_wording[first['wording']]]['completed'].remove(right_miss)
        self.right['ratings'][right_by_wording[second['wording']]]['support'] = 'uncertain'
        report = self.compare()
        summary = report['by_case'][case['case_id']]
        self.assertEqual(len(case['candidates']), summary['candidates'])
        self.assertEqual(1, summary['support_disagreements'])
        self.assertEqual(1, summary['checklist_disagreements'])
        self.assertEqual(1, summary['outcome_disagreements'])
        self.assertEqual(1, summary['criteria'][left_miss]['right_only'])
        self.assertEqual(1, summary['criteria'][right_miss]['left_only'])
        self.assertEqual(5, report['outcome_agreement']['agree'])
        self.assertEqual([{'left': False, 'right': False}, {'left': True, 'right': False}],
                         [row['supported_and_complete'] for row in report['disagreements']])
        for candidate_case in report['by_case'].values():
            for criterion in candidate_case['criteria'].values():
                self.assertEqual(candidate_case['candidates'],
                                 sum(value for key, value in criterion.items() if key != 'description'))

    def test_rejects_fresh_fingerprints_if_evidence_wording_or_attempt_mapping_changes(self):
        for change in ('evidence', 'wording', 'mapping'):
            with self.subTest(change=change):
                original_packet, original_key = self.right_packet, self.right_key
                self.right_packet, self.right_key = deepcopy(original_packet), deepcopy(original_key)
                case = self.right_packet['cases'][0]
                if change == 'evidence':
                    case['history'][0]['body'] = 'Different evidence.'
                elif change == 'wording':
                    case['candidates'][0]['wording'] += ' Different wording.'
                else:
                    rows = [row for row in self.right_key['attempts']
                            if row['case_id'] == case['case_id'] and row['candidate_id']]
                    first, second = next((a, b) for a in rows for b in rows
                                         if a['candidate_id'] != b['candidate_id'])
                    first['candidate_id'], second['candidate_id'] = second['candidate_id'], first['candidate_id']
                self.right_key['packet_sha256'] = self.right['packet_sha256'] = digest(self.right_packet)
                with self.assertRaisesRegex(ValueError, {'evidence': 'evidence and criteria',
                        'wording': 'distinct wordings', 'mapping': 'original attempts'}[change]):
                    self.compare()
                self.right_packet, self.right_key = original_packet, original_key

    def test_rejects_rating_file_from_wrong_seed(self):
        self.right = self.left
        with self.assertRaisesRegex(ValueError, 'exact reviewer packet'):
            self.compare()
