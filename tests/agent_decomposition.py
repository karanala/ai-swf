"""Synthetic decomposition worker regression."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agents.workers.decomposition_agent import DecompositionAgent

class WorkerTest(unittest.TestCase):
    def test_decomposition(self):
        worker=DecompositionAgent()
        payload=dict(kind=worker.config['kind'],mode='generate',workspace=True,target=dict(id='D',title='fixture'),
                     sources=[dict(id='S',text='Input')],variant=0,instruction='Draft')
        data=dict(stage=worker.config['stages'][0],payload=payload,state={})
        draft=dict(model='fixture',text='Sample')
        def infer(req):
            return draft
        self.assertEqual(worker.invoke(data,infer=infer),draft)
        payload['sources']=[dict(id='S')]
        with self.assertRaises(ValueError):
            worker.invoke(data,infer=infer)

if __name__=='__main__':
    unittest.main()
