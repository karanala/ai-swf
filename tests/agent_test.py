"""Synthetic test worker regression."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agents.workers.test_agent import TestAgent

class WorkerTest(unittest.TestCase):
    def test_test(self):
        worker=TestAgent()
        payload=dict(kind=worker.config['kind'],mode='generate',workspace=True,target=dict(id='D',title='fixture'),
                     sources=[dict(id='S',text='Input')],variant=0,instruction='Draft')
        data=dict(stage=worker.config['stages'][0],payload=payload,state={})
        draft=dict(model='fixture',text='Sample')
        def infer(req):
            return draft
        self.assertEqual(worker.invoke(data,infer=infer),draft)
        with self.assertRaises(ValueError):
            worker.invoke(data,infer=lambda q:dict(draft,passed=True))

if __name__=='__main__':
    unittest.main()
