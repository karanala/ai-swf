"""Synthetic coding worker regression."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agents.workers.coding_agent import CodingAgent

class WorkerTest(unittest.TestCase):
    def test_coding(self):
        worker=CodingAgent()
        payload=dict(kind=worker.config['kind'],mode='generate',workspace=True,target=dict(id='D',title='fixture'),
                     sources=[dict(id='S',text='Input')],variant=0,instruction='Draft')
        data=dict(stage=worker.config['stages'][0],payload=payload,state={})
        draft=dict(model='fixture',text='Sample')
        def infer(req):
            return draft
        payload.update(worker.context({'2':dict(id='R@2',text='Stop')},0,False,None))
        draft.update(language='cpp17',requirement_id='R',patch=dict(unified_diff='@@ fixture',deviation_proposals=[]))
        self.assertEqual(worker.invoke(data,infer=infer)['requirement_id'],'R')
        draft['requirement_id']='Other'
        with self.assertRaises(ValueError):
            worker.invoke(data,infer=infer)

if __name__=='__main__':
    unittest.main()
