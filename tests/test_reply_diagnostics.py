from contextlib import redirect_stdout
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from personal_context.reply_diagnostics import diagnose_reviews
from personal_context.reply_quality import summarize_reviews
from personal_context.reply_quality_cli import main
from personal_context.reply_review_form import rating_template
import test_reply_quality as fixtures


class ReplyDiagnosticsTests(unittest.TestCase):
    def setUp(self):
        original = fixtures.ReplyQualityTests()
        original.setUp()
        self.packet, self.key = original.prepare()
        self.ratings = original.ratings(self.packet, self.key)

    def test_modes_partition_every_attempt_and_criteria_distinguish_unrated_drafts(self):
        case = next(item for item in self.packet['cases'] if item['candidates'])
        candidate = case['candidates'][0]['id']
        omitted = next(iter(case['criteria']))
        self.ratings['ratings'][candidate]['completed'].remove(omitted)
        report = diagnose_reviews(self.packet, self.key, self.ratings)
        totals = summarize_reviews(self.packet, self.key, self.ratings)
        for condition, result in report['conditions'].items():
            for name, expected in totals['conditions'][condition].items():
                self.assertEqual(expected, sum(mode[name] for mode in result['by_mode'].values()))
            for case_id, criteria in result['criteria_by_case'].items():
                rows = [row for row in self.key['attempts']
                        if row['condition'] == condition and row['case_id'] == case_id]
                rated = sum(row['candidate_id'] is not None for row in rows)
                self.assertEqual(len(rows), 3)
                for criterion, counts in criteria.items():
                    omitted_count = sum(row['candidate_id'] == candidate and criterion == omitted for row in rows)
                    self.assertEqual((3, rated, rated - omitted_count),
                                     (counts['attempts'], counts['rated'], counts['completed']))

    def test_diagnostics_require_a_complete_rating_file(self):
        with self.assertRaises(ValueError):
            diagnose_reviews(self.packet, self.key, rating_template(self.packet))

    def test_coordinator_cli_writes_diagnostics(self):
        with TemporaryDirectory() as directory:
            ratings = Path(directory) / 'ratings.json'
            output = Path(directory) / 'diagnostics.json'
            ratings.write_text(json.dumps(self.ratings))
            with redirect_stdout(io.StringIO()):
                main(['diagnose', str(fixtures.FIXTURE / 'manifest.json'),
                      str(fixtures.ROOT / 'experiments/reply-union-2026-11-13/results.json'),
                      str(fixtures.FIXTURE / 'criteria.json'), '--seed', '17',
                      '--ratings', str(ratings), '--output', str(output)])
            self.assertEqual(diagnose_reviews(self.packet, self.key, self.ratings), json.loads(output.read_text()))
