"""Review-only research cites both source families and stays at the hold."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agents.core import hold_research
from agents.core.supervisor import Workflow


class HoldResearch(unittest.TestCase):
    def test_explicit_evidence_and_approval_gate(self):
        saved=dict(project=dict(id='fixture'),event=[],pipeline=dict(
            history=[],approved={},error='Missing decision',root='ITEM@1'))
        calls=[]
        result=dict(proposal='Retain current behavior until supported.',guidance='Keep the existing baseline.',
                    assumptions=['No evidence of an approved alternative.'],questions=[],
                    citations=['ITEM@1/S0001','PUBLIC-01'])
        def model(payload):
            calls.append(payload)
            return dict(model='fixture-local',text=json.dumps(result))
        work=Workflow(saved,model,None,lambda _:None)
        work.next=lambda:1
        work.basis=lambda stage:'prior'
        work.sources=lambda stage:[dict(id='ITEM@1/S0001',text='Approved local scope.')]
        supplied=[dict(url='https://example.org/evidence#page=5',text='Optional design choice in defined circumstances.')]
        self.assertTrue(work.prepare(dict(cmd='researchHold',evidence=supplied)))
        work.run()
        proposal=work.f['guidanceHistory'][-1]
        self.assertEqual(proposal['status'],'proposed')
        self.assertEqual(proposal['citations'],result['citations'])
        self.assertEqual(calls[0]['mode'],'researchHold')
        self.assertEqual(calls[0]['sources'][-1]['url'],supplied[0]['url'])
        self.assertFalse(work.f['resume'])
        with self.assertRaisesRegex(ValueError,'Approve or reject'):
            work.prepare(dict(cmd='generate'))
        result['citations']=['PUBLIC-01','INVENTED-02']
        with self.assertRaisesRegex(ValueError,'cite supplied'):
            hold_research.decode(json.dumps(result),{'ITEM@1/S0001'},{'PUBLIC-01'})
        with self.assertRaises(ValueError):
            hold_research.evidence([dict(url='https://example.org/?q=private',text='An example excerpt is present.')])


if __name__=='__main__':
    unittest.main()
