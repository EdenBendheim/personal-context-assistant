from contextlib import redirect_stderr
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import test_reply_quality as fixtures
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
