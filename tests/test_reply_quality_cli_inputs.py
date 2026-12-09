from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import test_reply_quality as fixtures
from personal_context.live_generation import load_study
from personal_context.reply_quality import prepare_reviews
from personal_context.reply_quality_cli import main


class ReplyQualityCLIInputTests(unittest.TestCase):
    def test_duplicate_study_or_criterion_fields_fail_before_form_export(self):
        original_study = fixtures.ROOT / 'experiments/reply-union-2026-11-13/results.json'
        original_criteria = fixtures.FIXTURE / 'criteria.json'
        with TemporaryDirectory() as directory:
            altered_study = Path(directory) / 'study.json'
            altered_criteria = Path(directory) / 'criteria.json'
            output = Path(directory) / 'review.html'
            altered_study.write_text(original_study.read_text().replace(
                '"version": 1', '"version": 2, "version": 1', 1))
            altered_criteria.write_text(original_criteria.read_text().replace(
                '"thanks":', '"thanks": "Altered criterion.", "thanks":', 1))
            for study, criteria, label in (
                (altered_study, original_criteria, 'Study'),
                (original_study, altered_criteria, 'Criteria'),
            ):
                with self.subTest(label=label), redirect_stderr(io.StringIO()) as stderr:
                    with self.assertRaises(SystemExit) as error:
                        main(['form', str(fixtures.FIXTURE / 'manifest.json'), str(study), str(criteria),
                              '--seed', '17', '--output', str(output)])
                    self.assertEqual(2, error.exception.code)
                    self.assertIn(f'{label} JSON has a duplicate field', stderr.getvalue())
                    self.assertFalse(output.exists())

    def test_compare_can_validate_a_second_seed_and_score_remains_packet_bound(self):
        fixture = fixtures.ReplyQualityTests()
        fixture.setUp()
        first, first_key = fixture.prepare()
        second, second_key = prepare_reviews(fixture.inputs, fixture.study, fixture.criteria, seed=29)
        base = [str(fixtures.FIXTURE / 'manifest.json'),
                str(fixtures.ROOT / 'experiments/reply-union-2026-11-13/results.json'),
                str(fixtures.FIXTURE / 'criteria.json'), '--seed', '17']
        with TemporaryDirectory() as directory:
            left, right, output = (Path(directory) / name for name in ('left.json', 'right.json', 'result.json'))
            left.write_text(json.dumps(fixture.ratings(first, first_key)))
            right.write_text(json.dumps(fixture.ratings(second, second_key)))
            pair_options = ['--ratings', str(left), '--second-ratings', str(right), '--output', str(output)]
            for args, diagnosis in (
                (['compare', *base, *pair_options], 'exact reviewer packet'),
                (['compare', *base, *pair_options, '--second-seed', '30'], 'exact reviewer packet'),
                (['score', *base, '--ratings', str(left), '--output', str(output), '--second-seed', '29'],
                 'for compare only'),
            ):
                with self.subTest(action=args[0], diagnosis=diagnosis), redirect_stderr(io.StringIO()) as stderr:
                    with self.assertRaises(SystemExit) as error:
                        main(args)
                    self.assertEqual(2, error.exception.code)
                    self.assertIn(diagnosis, stderr.getvalue())
                    self.assertFalse(output.exists())
            with redirect_stdout(io.StringIO()):
                main(['compare', *base, *pair_options, '--second-seed', '29'])
            result = json.loads(output.read_text())
            self.assertEqual(result['second_packet_sha256'], second_key['packet_sha256'])
            self.assertEqual([], result['disagreements'])

    def test_archived_review_compares_with_scripted_reshuffle(self):
        fixture = fixtures.ROOT / 'examples/reply_quality_evaluation'
        archive = fixtures.ROOT / 'experiments/reply-prompts-2026-11-16'
        study_path = archive / 'evaluation-results.json'
        archived_ratings_path = archive / 'evaluation-ratings.json'
        inputs = load_study(fixture / 'manifest.json')
        study = json.loads(study_path.read_text())
        criteria = json.loads((fixture / 'criteria.json').read_text())
        archived = json.loads(archived_ratings_path.read_text())
        original, _ = prepare_reviews(inputs, study, criteria, seed=29)
        shuffled, key = prepare_reviews(inputs, study, criteria, seed=20261204)
        original_ids = {(case['case_id'], row['wording']): row['id']
                        for case in original['cases'] for row in case['candidates']}
        right = dict(archived, packet_sha256=key['packet_sha256'], ratings={})
        moved = 0
        for case in shuffled['cases']:
            for row in case['candidates']:
                original_id = original_ids[case['case_id'], row['wording']]
                moved += original_id != row['id']
                right['ratings'][row['id']] = archived['ratings'][original_id].copy()
        self.assertEqual((24, 22), (len(right['ratings']), moved))
        base = [str(fixture / 'manifest.json'), str(study_path), str(fixture / 'criteria.json')]
        with TemporaryDirectory() as directory, redirect_stdout(io.StringIO()):
            right_file = Path(directory) / 'scripted-second.json'
            right_file.write_text(json.dumps(right))
            right_score_file = Path(directory) / 'right-score.json'
            main(['score', *base, '--seed', '20261204', '--ratings', str(right_file),
                  '--output', str(right_score_file)])
            expected_score = json.loads((archive / 'evaluation-scores.json').read_text())
            self.assertEqual(expected_score['conditions'], json.loads(right_score_file.read_text())['conditions'])
            args = ['compare', *base, '--seed', '29', '--ratings', str(archived_ratings_path),
                    '--second-seed', '20261204', '--second-ratings', str(right_file)]
            match = Path(directory) / 'match.json'
            main([*args, '--output', str(match)])
            comparison = json.loads(match.read_text())
            self.assertEqual([], comparison['disagreements'])
            self.assertEqual(dict(agree=24, total=24, fraction=1.0), comparison['outcome_agreement'])
            self.assertFalse(comparison['identical_rating_files'])

            passed = next(row for row in expected_score['attempts']
                          if row.get('complete') and row.get('support') == 'supported')
            case = next(case for case in original['cases'] if case['case_id'] == passed['case_id'])
            wording = next(row['wording'] for row in case['candidates'] if row['id'] == passed['candidate_id'])
            right_case = next(case for case in shuffled['cases'] if case['case_id'] == passed['case_id'])
            right_id = next(row['id'] for row in right_case['candidates'] if row['wording'] == wording)
            right['ratings'][right_id].update(support='uncertain', note='Scripted disagreement for verification.')
            right_file.write_text(json.dumps(right))
            changed = Path(directory) / 'changed.json'
            main([*args, '--output', str(changed)])
            comparison = json.loads(changed.read_text())
            self.assertEqual(1, len(comparison['disagreements']))
            row = comparison['disagreements'][0]
            self.assertEqual((passed['candidate_id'], right_id, {'left': True, 'right': False}),
                             (row['candidate_id'], row['right_candidate_id'], row['supported_and_complete']))
