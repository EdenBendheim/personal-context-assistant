from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import test_reply_quality as fixtures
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
