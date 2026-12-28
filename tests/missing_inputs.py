"""Synthetic regression for review-only proposals on held coding units."""
import copy
import json
import runpy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agents.core.supervisor import Workflow


class MissingInputs(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.payload = dict(icd='Accept a typed sample on the input interface.',
                            lld='Validate the sample before passing it to the output.',
                            questions=['Confirm the sample unit.'])
        approvals = {
            '0': dict(register=[dict(id='STK-0001')]),
            '2': dict(id='SWR-01@G1', register=[dict(id='SWR-0001', text='Process a sample.')]),
            '4': dict(id='ICD-01@G2', register=[dict(id='ICD-0001', text='Sample input.')]),
            '5': dict(id='LLD-01@G3', register=[dict(id='LLD-0001', text='Process input.')]),
        }
        self.state = dict(project=dict(id='synthetic'), event=[], pipeline=dict(
            approved=approvals, history=[], error='HOLD: Coding agent returned empty source.',
            batch=dict(i=6, rows=[], tries=1)))
        self.work = Workflow(self.state, self.infer, None, lambda work: None)
        self.work.next = lambda: 6
        self.work.impact_rows = lambda stage, k: [
            dict(i=2, id='SWR-0001'), dict(i=4, id='ICD-0001'), dict(i=5, id='LLD-0001')
        ]

    def infer(self, payload):
        self.calls.append(payload)
        return dict(model='synthetic-local', text=json.dumps(self.payload))

    def test_cited_proposals_leave_code_and_approvals_unchanged(self):
        approved = copy.deepcopy(self.work.ap)
        self.assertTrue(self.work.prepare(dict(cmd='proposeMissingInputs')))
        self.work.run()
        f = self.work.f
        self.assertEqual(self.work.ap, approved)
        self.assertEqual(f['batch']['rows'], [])
        self.assertFalse(f['resume'])
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.calls[0]['mode'], 'missingInputs')
        proposals = [row['proposal'] for row in f['impact']['rows'] if 'proposal' in row]
        self.assertEqual([p['text'] for p in proposals], [self.payload['icd'], self.payload['lld']])
        self.assertEqual(proposals[0]['inputReferences'], [
            'SWR-01@G1/SWR-0001', 'ICD-01@G2/ICD-0001', 'LLD-01@G3/LLD-0001'])
        self.assertTrue(all('choice' not in row for row in f['impact']['rows']))
        self.work.apply = lambda c: f.pop('impact')
        self.assertFalse(self.work.impact_command('applyChanges', {}))
        self.assertTrue(f['batch']['pause'])

    def test_runtime_returns_json_without_diagram_validation(self):
        runtime = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'prototype/local.py'))
        model = runtime['WRITER']

        def api(route, payload=None, port=None):
            if route in ('ps', 'tags'):
                return dict(models=[dict(name=model, digest=runtime['PINS'][model])])
            self.assertEqual(set(payload['format']['required']), {'icd', 'lld', 'questions'})
            return dict(done_reason='stop', prompt_eval_count=100, response=json.dumps(self.payload))

        request = dict(kind='design', mode='missingInputs', workspace=True,
                       sources=[dict(id='ICD-0001', text='Sample input.')])
        with patch.dict(runtime['infer'].__globals__, api=api):
            reply = runtime['infer'](request)
        self.assertEqual(json.loads(reply['text']), self.payload)
        self.assertEqual(reply['model'], model)

    def test_invalid_output_and_attempt_limit(self):
        self.payload = {'icd': 'Incomplete'}
        for _ in range(4):
            self.work.prepare(dict(cmd='proposeMissingInputs'))
            self.work.run()
            self.assertNotIn('impact', self.work.f)
            self.assertIn('invalid missing-input proposal', self.work.f['batch']['missingInputError'])
        with self.assertRaisesRegex(ValueError, 'Four proposal attempts'):
            self.work.prepare(dict(cmd='proposeMissingInputs'))


if __name__ == '__main__':
    unittest.main()
