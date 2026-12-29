"""Preserve long, multiline model hold diagnostics in the workflow checkpoint."""
import json
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agents.core.base_agent import diagnostic
from agents.core.supervisor import Workflow


class HoldDiagnostic(unittest.TestCase):
    def test_model_hold_survives_checkpoint(self):
        message = 'HOLD\n' + 'Missing approved behavior.\n' * 30 + 'Final decision needed.'
        saved = dict(project=dict(id='synthetic'), pipeline=dict(approved={}, history=[], attempts=0))
        work = Workflow(saved, lambda _: dict(model='local', text=message), None, lambda _: None)
        work.next = lambda: 1
        work.single = lambda _: work.ask(dict(kind='requirements'))
        work.run()
        self.assertEqual(work.f['error'], message)
        self.assertFalse(work.f['resume'])
        self.assertTrue(diagnostic('HOLD ' + 'x' * 11000).endswith('[Message shortened]'))

    def test_guidance_is_cited_saved_and_separately_approved(self):
        hold = 'HOLD\n' + 'Missing design inputs.\n' * 30
        calls = []
        saved = dict(project=dict(id='synthetic'), event=[], pipeline=dict(
            approved={}, history=[], error=hold, root='ITEM@1'))
        def infer(payload):
            calls.append(payload)
            return dict(model='synthetic',text=json.dumps(dict(
                proposal='Define the approved transition conditions.',
                guidance='Use only the approved conditions.',questions=['Who owns the transition?'])))
        work = Workflow(saved, infer, None, lambda _: None)
        work.next = lambda: 1
        work.basis = lambda _: 'fixture revision'
        work.sources = lambda *_: [dict(id='NEED@1/STK-0001',text='Fixture source')]
        self.assertTrue(work.prepare(dict(cmd='proposeHoldGuidance')))
        work.run()
        record = work.f['guidanceHistory'][0]
        self.assertEqual(record['references'], ['NEED@1/STK-0001'])
        self.assertEqual(calls[0]['target']['text'], hold)
        self.assertEqual(record['status'], 'proposed')
        self.assertEqual(work.f['error'], hold)
        self.assertFalse(work.f['resume'])
        with self.assertRaisesRegex(ValueError, 'Approve or reject'):
            work.prepare(dict(cmd='generate'))
        self.assertFalse(work.prepare(dict(cmd='approveHoldGuidance',why='Reviewed.')))
        self.assertEqual(record['status'], 'approved')
        self.assertEqual(work.ap, {})
        work.f.update(attempts=0,pending=None,batch=dict(i=1,tries=4,rows=[],basis='fixture revision'))
        work.validate_rows=lambda *_: None
        work.prepare(dict(cmd='reopenSet'))
        self.assertEqual(work.f['batch']['tries'], 0)
        self.assertEqual(work.f['error'], hold)
        self.assertTrue(work.prepare(dict(cmd='generate',guidance='Unapproved field text.')))
        self.assertEqual(work.guidance, record['guidance'])
        self.assertEqual(work.f['approvedGuidanceUnit'], record['unit'])


if __name__ == '__main__':
    unittest.main()
