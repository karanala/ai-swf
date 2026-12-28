import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agents.core.document_intelligence import semantic_plan
from agents.core.records import plan, segments
from agents.workers.requirements_agent import RequirementsAgent

class DocumentIntelligence(unittest.TestCase):
    def test_wrapped_source(self):
        text='Description\nBUFREQ_E_OVFL: No buffer of the required length can be\nprovided; reception is aborted.\n😀 End.'
        d=semantic_plan(text,'root')
        parts=segments(text,d)
        self.assertEqual(''.join(parts),text)
        self.assertTrue(any('can be\nprovided' in p for p in parts))
    def test_existing_checkpoint_heading(self):
        text='Description\nThe system shall stop.'
        d=plan(text,'root')
        calls=[]
        def request(q):
            calls.append(q)
            return dict(model='fixture',digest='pin',rows={r['id']:[r['text'].strip()] for r in q['sources']})
        RequirementsAgent().extract(dict(doc=d,root='root',item=text),request,lambda:None,lambda:False,lambda *a:None)
        self.assertEqual(d['rows'],[[],['The system shall stop.']])
        self.assertEqual(calls[0]['sources'][0]['id'],'S0002')
        self.assertEqual(d['done'],len(d['batches']))
if __name__=='__main__': unittest.main()
