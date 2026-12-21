from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from personal_context.generation_evaluation import evaluate_generation
from personal_context.generation import generate

FIXTURE=Path(__file__).resolve().parents[1]/'examples/drafting/manifest.json'
SCHEDULE_FIXTURE=FIXTURE.parents[1]/'schedule_checks/manifest.json'


class GenerationEvaluationTests(unittest.TestCase):
    def test_fixed_scripted_cases_keep_semantic_gaps_explicit_and_omit_private_bodies(self):
        result=evaluate_generation(FIXTURE)
        self.assertEqual(13,result['case_count']);self.assertEqual(13,result['passed']);self.assertEqual(0,result['failed'])
        self.assertFalse(result['model_inference_performed'])
        self.assertEqual(2,result['contradicted_fixture_wordings_requiring_human_review'])
        self.assertNotIn('demo Thursday',json.dumps(result))
        self.assertEqual(result['benchmark_sha256'],evaluate_generation(FIXTURE)['benchmark_sha256'])

    def test_runner_detects_disabled_review_gate(self):
        def broken(engine,request,provider):
            result=generate(engine,request,provider)
            if result['status']=='needs_review':result['support_review_required']=False
            return result
        with patch('personal_context.generation_evaluation.generate',side_effect=broken):
            self.assertGreater(evaluate_generation(FIXTURE)['failed'],0)

    def test_schedule_cases_require_exact_hints_without_reporting_draft_values(self):
        report = evaluate_generation(SCHEDULE_FIXTURE)
        self.assertEqual(11, report['passed'])
        self.assertEqual([0, 1, 2, 0, 0, 1, 1, 1, 0, 1, 1],
                         [row['schedule_check_count'] for row in report['cases']])
        self.assertTrue(all(row['schedule_checks_match'] for row in report['cases']))
        self.assertEqual(6, report['contradicted_fixture_wordings_requiring_human_review'])
        self.assertNotIn('4 pm', json.dumps(report))

        def wrong_hint(engine, request, provider):
            result = generate(engine, request, provider)
            for check in result.get('schedule_checks', []):
                check['segment'] += 1
            return result

        with patch('personal_context.generation_evaluation.generate', side_effect=wrong_hint):
            self.assertEqual(7, evaluate_generation(SCHEDULE_FIXTURE)['failed'])

    def test_mutated_manifest_identity_and_duplicate_cases_are_rejected(self):
        manifest=json.loads(FIXTURE.read_text())
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'manifest.json';(path.parent/'messages.jsonl').write_bytes((FIXTURE.parent/'messages.jsonl').read_bytes())
            for data in (manifest|dict(version=True),manifest|dict(messages='../elsewhere'),
                         manifest|dict(cases=manifest['cases']*2)):
                path.write_text(json.dumps(data))
                with self.assertRaises(ValueError):evaluate_generation(path)

    def test_duplicate_fixture_fields_fail_before_provider_invocation(self):
        manifest = FIXTURE.read_bytes()
        messages = (FIXTURE.parent / 'messages.jsonl').read_bytes()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'manifest.json'
            jsonl = path.with_name('messages.jsonl')
            path.write_bytes(manifest.replace(b'"query": "demo"', b'"query": "ignored","query": "demo"', 1))
            jsonl.write_bytes(messages)
            with self.assertRaisesRegex(ValueError, 'manifest.*unique fields'):
                evaluate_generation(path)
            path.write_bytes(manifest)
            jsonl.write_bytes(messages.replace(b'"body":', b'"body":"ignored","body":', 1))
            with self.assertRaisesRegex(ValueError, 'message line 1.*unique fields'):
                evaluate_generation(path)

    def test_fixture_size_limit_accepts_the_boundary(self):
        manifest = FIXTURE.read_bytes().ljust(200_000)
        messages = (FIXTURE.parent / 'messages.jsonl').read_bytes().ljust(200_000)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'manifest.json'
            jsonl = path.with_name('messages.jsonl')
            path.write_bytes(manifest)
            jsonl.write_bytes(messages)
            self.assertEqual(13, evaluate_generation(path)['passed'])
            path.write_bytes(manifest + b' ')
            with self.assertRaisesRegex(ValueError, 'manifest exceeds'):
                evaluate_generation(path)
            path.write_bytes(manifest)
            jsonl.write_bytes(messages + b' ')
            with self.assertRaisesRegex(ValueError, 'messages exceeds'):
                evaluate_generation(path)

    def test_invalid_schedule_annotations_fail_before_the_provider(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'manifest.json'
            path.with_name('messages.jsonl').write_bytes((SCHEDULE_FIXTURE.parent / 'messages.jsonl').read_bytes())
            manifest = json.loads(SCHEDULE_FIXTURE.read_bytes())
            hint = {'kind': 'time', 'text': '2 pm'}
            check = {'segment': 1, 'unmatched': [hint]}
            for value in (None, [check, check], [check | {'segment': True}], [check | {'unmatched': []}],
                          [check | {'unmatched': [hint | {'kind': 'clock'}]}]):
                with self.subTest(value=value):
                    manifest['cases'][0]['expected_schedule_checks'] = value
                    path.write_text(json.dumps(manifest))
                    with patch('personal_context.generation_evaluation.generate') as provider:
                        with self.assertRaisesRegex(ValueError, 'Invalid expected scheduling hints'):
                            evaluate_generation(path)
                        provider.assert_not_called()
