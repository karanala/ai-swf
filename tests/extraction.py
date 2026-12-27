"""Verify the actual local protocol using a synthetic Ollama transport."""
import json
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch

infer = runpy.run_path(str(Path(__file__).resolve().parents[1]/'prototype/local.py'))['infer']
request = dict(kind='requirements', mode='extract', context={'before':'Context only'},
               sources=[{'id':'S0001','text':'Tank controls'}, {'id':'S0002','text':'Stop flow. Sound alarm.'}])

class Extraction(unittest.TestCase):
    def model(self,text,reason='stop',req=request):
        def api(route,payload=None,port=None):
            if route=='ps': return {'models':[]}
            self.assertEqual(payload['format']['required'],['S0001','S0002'])
            self.assertEqual(json.loads(payload['prompt'])['segments'],request['sources'])
            self.assertFalse(payload['stream'])
            return {'response':text,'prompt_eval_count':200,'done_reason':reason}
        with patch.dict(infer.__globals__,ready=lambda model,mode:(11439,model,None),api=api):
            return infer(req)

    def test_multiple_and_background(self):
        rows={'S0001':[],'S0002':['Flow shall stop.','An alarm shall sound.']}
        self.assertEqual(self.model(json.dumps(rows))['rows'],rows)
        self.assertTrue(self.model('{','length')['split'])

    def test_no_missing_or_invented_ids(self):
        for text in ['{}','{"S0001":[],"S0003":[]}','{"S0001":[],"S0002":[],"S0001":[]}',
                     '{"S0001":[],"S0002":["guess"]}']:
            with self.assertRaises(ValueError):
                self.model(text)

    def test_diagnostics_and_comment(self):
        for value,reason in [('must stop','Missing'),('','Empty'),('x'*2601,'Over'),(7,'Expected plain text')]:
            with self.assertRaisesRegex(ValueError,'S0002 · Draft 1 · '+reason):
                self.model(json.dumps({'S0001':[],'S0002':[value]}))
        with self.assertRaisesRegex(ValueError,'credential'):
            self.model('',req=dict(request,comment='password='+'abc'))
        _,prompt,_=infer.__globals__['extraction_request'](dict(request,comment='Keep units',feedback='Missing shall'))
        self.assertEqual(json.loads(prompt)['comment'],'Keep units')
        self.assertEqual(json.loads(prompt)['feedback'],'Missing shall')

    def test_block_secrets_before_inference(self):
        with self.assertRaisesRegex(ValueError,'credential'):
            self.model('',req=dict(request,context={'before':'password='+'abc'}))

if __name__=='__main__':
    unittest.main()
