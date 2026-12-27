"""Synthetic architecture worker regression."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agents.workers.architecture_agent import ArchitectureAgent

class WorkerTest(unittest.TestCase):
    def test_architecture(self):
        worker=ArchitectureAgent()
        payload=dict(kind=worker.config['kind'],mode='generate',workspace=True,target=dict(id='D',title='fixture'),
                     sources=[dict(id='S',text='Input')],variant=0,instruction='Draft')
        data=dict(stage=worker.config['stages'][0],payload=payload,state={})
        draft=dict(model='fixture',text='Sample')
        def infer(req):
            return draft
        renders=[]
        result=worker.invoke(data,infer=infer,render=renders.append,checkpoint=self.fail)
        self.assertEqual(renders,[draft['text']])
        self.assertEqual(result['diagramAudit']['outcome'],'rendered')
        data['stage']=5
        with self.assertRaises(ValueError):
            worker.invoke(data,infer=infer,render=renders.append,checkpoint=self.fail)

if __name__=='__main__':
    unittest.main()
