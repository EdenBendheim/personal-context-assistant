from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO

from personal_context.evidence_coverage import coverage, load_annotations
from personal_context.live_generation import load_study

ROOT = Path(__file__).resolve().parents[1]


class EvidenceCoverageTests(unittest.TestCase):
    def setUp(self):
        self.inputs = load_study(ROOT/'examples/local_reply/manifest.json')
        self.path = ROOT/'examples/local_reply/coverage.json'

    def test_original_equipment_failure_is_visible_without_scoring_replies(self):
        annotations = load_annotations(self.path, self.inputs)
        report = coverage(self.inputs, annotations, split='all')
        self.assertEqual(24, len(report['cases']))
        self.assertEqual(12, report['contextual_source_cases'])
        self.assertEqual(10, report['complete_contextual_source_cases'])
        equipment = [r for r in report['cases'] if r['case_id'] == 'hana-equipment' and r['mode'] != 'generic']
        self.assertTrue(all(r['missing'] == [('synthetic', 'hana-2')] for r in equipment))
        self.assertNotIn('Bring the tripod', json.dumps(report))
        self.assertIsNone(next(r for r in report['cases'] if r['case_id'] == 'ivy-invoice')['required_source_recall'])

    def test_changed_fixture_foreign_future_duplicate_or_missing_labels_are_refused(self):
        original = json.loads(self.path.read_text())
        bad = []
        for value in ([dict(source='synthetic', id='ivy-2')], [dict(source='synthetic', id='alex-2')],
                      [dict(source='synthetic', id='absent')], [dict(source='synthetic', id='hana-2')]*2):
            d = deepcopy(original); d['required_sources']['hana-equipment'] = value; bad.append(d)
        d = deepcopy(original); d['study_sha256'] = 'changed'; bad.append(d)
        d = deepcopy(original); del d['required_sources']['hana-equipment']; bad.append(d)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'labels.json'
            for doc in bad:
                path.write_text(json.dumps(doc))
                with self.assertRaises(ValueError): load_annotations(path, self.inputs)

    def test_repeated_case_annotation_cannot_hide_required_evidence(self):
        original = json.loads(self.path.read_text())
        labels = json.dumps(original['required_sources'])
        original['required_sources'] = None
        header = json.dumps(original).replace('null', '{"hana-equipment": [], ' + labels[1:], 1)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'labels.json'
            path.write_text(header)
            with self.assertRaisesRegex(ValueError, 'Source annotation file contains a repeated JSON field'):
                load_annotations(path, self.inputs)
            path.write_bytes(b' ' * 100_001)
            with self.assertRaisesRegex(ValueError, 'Source annotation file exceeds 100,000 bytes'):
                load_annotations(path, self.inputs)

    def test_new_followup_inputs_validate_without_evaluation_or_model_calls(self):
        from personal_context.evidence_coverage import main
        root=ROOT/'examples/reply_followups';out=StringIO()
        args=['audit',str(root/'manifest.json'),str(root/'coverage.json'),'--validate-only']
        with patch('sys.argv',args),patch('personal_context.evidence_coverage.coverage',side_effect=AssertionError('evaluated')),redirect_stdout(out):
            main()
        result=json.loads(out.getvalue())
        self.assertTrue(result['valid']);self.assertEqual(12,result['case_count']);self.assertFalse(result['retrieval_performed'])
