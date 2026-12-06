from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from personal_context.reply_diagnostics import contrast_reviews, diagnose_reviews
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

    def test_contrast_pairs_case_modes_and_retains_no_draft_attempts(self):
        left, right = 'schema', 'prompt_only'
        result = contrast_reviews(self.packet, self.key, self.ratings, baseline=left, comparison=right)
        reverse = contrast_reviews(self.packet, self.key, self.ratings, baseline=right, comparison=left)
        score = summarize_reviews(self.packet, self.key, self.ratings)['conditions']
        self.assertEqual(9, result['total']['pairs'])
        self.assertEqual(score[right]['supported_and_complete'],
                         result['total']['gained'] + result['total']['both_passed'])
        self.assertEqual(score[left]['supported_and_complete'],
                         result['total']['lost'] + result['total']['both_passed'])
        self.assertEqual(result['total']['gained'], reverse['total']['lost'])
        self.assertEqual(result['total']['lost'], reverse['total']['gained'])
        for mode in result['by_mode'].values():
            self.assertEqual(3, mode['pairs'])
        for row in result['pairs']:
            self.assertIn('transition', row)
            for column, condition in (('baseline', left), ('comparison', right)):
                attempt = next(r for r in self.key['attempts'] if r['condition'] == condition
                               and (r['case_id'], r['mode']) == (row['case_id'], row['mode']))
                self.assertEqual(attempt['status'], row[column]['status'])
                self.assertEqual(attempt['candidate_id'], row[column]['candidate_id'])
                if attempt['status'] != 'needs_review':
                    self.assertIsNone(row[column]['support'])
                    self.assertIsNone(row[column]['task_complete'])
                    self.assertFalse(row[column]['passed'])

    def test_contrast_cli_requires_two_distinct_known_conditions(self):
        with TemporaryDirectory() as directory:
            ratings = Path(directory) / 'ratings.json'
            output = Path(directory) / 'contrast.json'
            ratings.write_text(json.dumps(self.ratings))
            args = ['contrast', str(fixtures.FIXTURE / 'manifest.json'),
                    str(fixtures.ROOT / 'experiments/reply-union-2026-11-13/results.json'),
                    str(fixtures.FIXTURE / 'criteria.json'), '--seed', '17',
                    '--ratings', str(ratings), '--output', str(output), '--baseline', 'schema']
            for comparison in ([], ['--comparison', 'schema'], ['--comparison', 'missing']):
                with self.subTest(comparison=comparison), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                    main([*args, *comparison])
                self.assertFalse(output.exists())
            with redirect_stdout(io.StringIO()):
                main([*args, '--comparison', 'prompt_only'])
            result = json.loads(output.read_text())
            self.assertEqual(('schema', 'prompt_only', 9),
                             (result['baseline'], result['comparison'], result['total']['pairs']))

    def test_duplicate_candidate_id_cannot_replace_a_previous_rating(self):
        with TemporaryDirectory() as directory:
            normal = Path(directory) / 'ratings.json'
            ambiguous = Path(directory) / 'ambiguous.json'
            normal.write_text(json.dumps(self.ratings))
            document = json.dumps(self.ratings)
            candidate_id = next(iter(self.ratings['ratings']))
            field = json.dumps(candidate_id) + ': '
            contradictory = dict(self.ratings['ratings'][candidate_id], support='unsupported')
            ambiguous.write_text(document.replace(field, field + json.dumps(contradictory) + ', ' + field, 1))
            base = [str(fixtures.FIXTURE / 'manifest.json'),
                    str(fixtures.ROOT / 'experiments/reply-union-2026-11-13/results.json'),
                    str(fixtures.FIXTURE / 'criteria.json'), '--seed', '17']
            for action, options in (
                ('diagnose', ['--ratings', str(ambiguous)]),
                ('compare', ['--ratings', str(normal), '--second-ratings', str(ambiguous)]),
            ):
                output = Path(directory) / f'{action}.json'
                stderr = io.StringIO()
                with self.subTest(action=action):
                    with redirect_stdout(io.StringIO()), redirect_stderr(stderr), self.assertRaises(SystemExit) as error:
                        main([action, *base, *options, '--output', str(output)])
                    self.assertEqual(2, error.exception.code)
                    self.assertIn('duplicate field', stderr.getvalue())
                    self.assertFalse(output.exists())

    def test_coordinator_rejects_unknown_rating_fields(self):
        altered = dict(self.ratings, unexpected_coordinator_field=True)
        with self.assertRaisesRegex(ValueError, 'ratings file fields'):
            diagnose_reviews(self.packet, self.key, altered)

    def test_archived_scores_and_paired_outcomes_replay(self):
        fixture = fixtures.ROOT / 'examples/reply_quality_evaluation'
        archive = fixtures.ROOT / 'experiments/reply-prompts-2026-11-16'

        def read(path):
            return json.loads(path.read_text())

        with TemporaryDirectory() as directory:
            base = [str(fixture / 'manifest.json'), str(archive / 'evaluation-results.json'),
                    str(fixture / 'criteria.json'), '--seed', '29',
                    '--ratings', str(archive / 'evaluation-ratings.json')]
            reports = {}
            for action, options in (
                ('score', []), ('diagnose', []),
                ('contrast', ['--baseline', 'grounded-draft-v4', '--comparison', 'grounded-draft-v5']),
            ):
                output = Path(directory) / f'{action}.json'
                with redirect_stdout(io.StringIO()):
                    main([action, *base, '--output', str(output), *options])
                reports[action] = read(output)
        self.assertEqual(read(archive / 'evaluation-scores.json'), reports['score'])
        self.assertEqual(dict(pairs=18, gained=5, lost=1, both_passed=2, neither_passed=10),
                         reports['contrast']['total'])
        for condition in ('grounded-draft-v4', 'grounded-draft-v5'):
            counts = reports['diagnose']['conditions'][condition]
            donation = counts['criteria_by_case']['donation']['ask']
            self.assertEqual(3, donation['attempts'])
            self.assertEqual(int(condition.endswith('v5')), donation['rated'])
            self.assertEqual(18, sum(mode['attempts'] for mode in counts['by_mode'].values()))
