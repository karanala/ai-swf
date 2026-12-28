"""Offline regressions for source-ID-preserving extraction recovery."""
import copy
import json
import runpy
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from unittest.mock import patch

from agents.core.base_agent import Repair
from agents.core.records import plan
from agents.workers.requirements_agent import RequirementsAgent


def source(*lines):
    text='\n'.join(lines)
    return dict(root='root',item=text,doc=plan(text,'root'))


def reply(q,digest='pin'):
    return dict(model='fixture',digest=digest,rows={r['id']:[r['text'].strip()] for r in q['sources']})


class Recovery(unittest.TestCase):
    def setUp(self):
        self.agent=RequirementsAgent()

    def run_extract(self,f,request):
        self.agent.extract(f,request,lambda:None,lambda:False,lambda *args:None)

    def test_single_segment_truncation_retries_with_same_id(self):
        f=source('The system shall stop.')
        original=copy.deepcopy(f['doc']['ends'])
        calls=[]
        def request(q):
            calls.append(q)
            return {'split':True} if len(calls)==1 else reply(q)
        self.run_extract(f,request)
        self.assertEqual(calls[0]['sources'],calls[1]['sources'])
        self.assertEqual(calls[1]['variant'],1)
        self.assertIn('truncated',calls[1]['feedback'])
        self.assertEqual(f['doc']['ends'],original)
        self.assertEqual(f['doc']['rows'],[['The system shall stop.']])
        self.assertEqual(f['doc']['done'],1)

    def test_persistent_single_truncation_does_not_commit(self):
        f=source('The system shall stop.')
        with self.assertRaisesRegex(Repair,'S0001.*truncated'):
            self.run_extract(f,lambda q:{'split':True})
        self.assertEqual(f['doc']['done'],0)
        self.assertEqual(f['doc']['rows'],[])
        self.assertEqual(f['doc']['tries'],2)

    def test_multi_segment_split_is_preserved(self):
        f=source('The system shall stop.','The system shall alert.')
        ids=[]
        def request(q):
            ids.append([r['id'] for r in q['sources']])
            return {'split':True} if len(q['sources'])>1 else reply(q)
        self.run_extract(f,request)
        self.assertEqual(ids,[['S0001','S0002'],['S0001'],['S0002']])
        self.assertEqual(f['doc']['done'],2)
        self.assertEqual(len(f['doc']['rows']),2)

    def test_digest_change_holds_preserving_completed_rows(self):
        f=source('The system shall stop.','The system shall alert.')
        d=f['doc']
        d.update(batches=[[0,1],[1,2]],done=1,model='fixture',digest='pin',
                 rows=[['The system shall stop.']])
        with self.assertRaisesRegex(ValueError,'digest differs'):
            self.run_extract(f,lambda q:reply(q,'different'))
        self.assertEqual(d['digest'],'pin')
        self.assertEqual(d['done'],1)
        self.assertEqual(d['rows'],[['The system shall stop.']])

    def test_invalid_ids_do_not_partially_commit(self):
        f=source('The system shall stop.','The system shall alert.')
        def request(q):
            return dict(model='fixture',digest='pin',rows={'S0001':['The system shall stop.']})
        with self.assertRaisesRegex(Repair,'Missing: S0002'):
            self.run_extract(f,request)
        self.assertEqual(f['doc']['rows'],[])
        self.assertEqual(f['doc']['done'],0)

    def test_unvalidated_draft_is_rejected_at_checkpoint(self):
        f=source('The system shall stop.')
        with self.assertRaisesRegex(Repair,'Missing the word'):
            self.run_extract(f,lambda q:dict(model='fixture',digest='pin',rows={'S0001':['It might stop.']}))
        self.assertEqual(f['doc']['rows'],[])

    def test_prompt_explicit_mapping(self):
        system,_,schema=self.agent.extraction_request(dict(sources=[dict(id='S0001',text='Overview')]))
        self.assertIn('every supplied segment ID',system)
        self.assertIn('Use [] only',system)
        self.assertEqual(schema['required'],['S0001'])
        self.assertEqual(self.agent.checked_rows('{"S0001":[]}',schema['required']),{'S0001':[]})

    def test_actual_runtime_adaptive_output_budget(self):
        # Only mock the model inventory read and Ollama transport; run the real
        # runtime request builder without requiring installed models.
        real_read=Path.read_text
        def read(path,*args,**kwargs):
            if path.name=='03-local-observations.json':
                return json.dumps({'inventory':[]})
            return real_read(path,*args,**kwargs)
        with patch.object(Path,'read_text',read):
            runtime=runpy.run_path(str(Path(__file__).resolve().parents[1]/'agents/runtime.py'))
        budgets=[]
        def api(route,payload=None,port=None):
            if route=='ps':
                return {'models':[]}
            budgets.append((payload['options']['num_predict'],payload['options']['num_ctx']))
            return dict(done_reason='length',response='{',prompt_eval_count=200)
        infer=runtime['infer_once']
        with patch.dict(infer.__globals__,api=api,ready=lambda model,mode:(11439,model,None)):
            base=dict(mode='extract',kind='requirements',sources=[dict(id='S0001',text='The system shall stop.')])
            self.assertTrue(infer(dict(base,variant=0))['split'])
            self.assertTrue(infer(dict(base,variant=1))['split'])
            self.assertTrue(infer(dict(base,variant=1,sources=base['sources']+[dict(id='S0002',text='Overview')]))['split'])
        self.assertEqual([x[0] for x in budgets],[4096,8192,2048])
        self.assertGreaterEqual(budgets[1][1],16384)


if __name__=='__main__':
    unittest.main()
