"""Synthetic design worker regression."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agents.workers.design_agent import DesignAgent

class WorkerTest(unittest.TestCase):
    def test_design(self):
        worker=DesignAgent()
        payload=dict(kind=worker.config['kind'],mode='generate',workspace=True,target=dict(id='D',title='fixture'),
                     sources=[dict(id='S',text='Input')],variant=0,instruction='Draft')
        data=dict(stage=worker.config['stages'][0],payload=payload,state={})
        draft=dict(model='fixture',text='Sample')
        def infer(req):
            return draft
        from agents.core.base_agent import DiagramError
        saves=[]
        def fail(text):
            raise DiagramError('syntax')
        def generate(req):
            return dict(draft,designFormat=req.get('designFormat','diagram'))
        result=worker.invoke(data,infer=generate,render=fail,checkpoint=lambda:saves.append(True))
        self.assertEqual(len(saves),5)  # original plus four repairs
        self.assertEqual(result['designFormat'],'text')
        self.assertNotIn('diagramAudit',data['state'])

if __name__=='__main__':
    unittest.main()
