import copy
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agents.core.docling_adapter import evidence_index
from agents.core.records import register, segments
from agents.core.structured_source import prepare_structured, structured_plan
from agents.core.supervisor import Workflow
from prototype.vault import Vault, project_files

class EvidenceTests(unittest.TestCase):
    def test_definition_reference_and_continuation(self):
        texts = ['[SWS_Dcm_00001]', '[SWS_Dcm_CONSTR_00002] title ⌈The system shall', 'not fail.⌋', '[SWS_Dcm_00003] ⌈Incomplete']
        doc = {'texts': [dict(text=t, self_ref=str(i), label='text') for i,t in enumerate(texts)]}
        out = evidence_index(doc)
        self.assertEqual([r['text'] for r in out['elements']], texts)
        self.assertEqual(out['references'], [dict(id='SWS_Dcm_00001', ref='0')])
        self.assertEqual(out['definitions'][0]['refs'], ['1','2'])
        self.assertTrue(out['definitions'][0]['complete'])
        self.assertFalse(out['definitions'][1]['complete'])


def fixture():
    content = [
        ('title','Description'),
        ('text','[SWS_Dcm_00999]'),
        ('text','[SWS_Dcm_00001] ⌈The system shall'),
        ('text','stop 😀.⌋'),
        ('text','[SWS_Dcm_00002] ⌈The system shall stop 😀.⌋'),
        ('text','[SWS_Dcm_00003] ⌈Unclosed'),
        ('text','[SWS_Dcm_00004] ⌈The system shall start.⌋'),
        ('text','long ' * 220)]
    texts = [dict(self_ref=f'#/texts/{i}', text=text, label=label,
                  parent={'$ref':'#/body'}, prov=[{'page_no':2}], children=[])
             for i,(label,text) in enumerate(content)]
    table = dict(self_ref='#/tables/0', label='table', children=[], parent={'$ref':'#/body'},
                 data={'table_cells':[{'text':'The system shall report status.', 'start_row_offset_idx':1}]})
    return json.dumps(dict(schema_name='DoclingDocument', name='Synthetic',
                           texts=texts, tables=[table], groups=[dict(self_ref='#/groups/0', name='Group',
                           label='list', children=[{'$ref':texts[0]['self_ref']}])],
                           body={'children':[{'$ref':'#/groups/0'}]+[
                           {'$ref':v['self_ref']} for v in texts[1:]+[table]]}),ensure_ascii=False)


class FullIntegration(unittest.TestCase):
    def test_projection_bounds_and_ids(self):
        prepared = prepare_structured(fixture())
        m = prepared['structuredSource']
        d = structured_plan(prepared['item'],m,'ITEM@1')
        parts = segments(prepared['item'],d)
        self.assertEqual(''.join(parts),prepared['item'])
        self.assertTrue(all(len(p.encode())<=600 for p in parts))
        self.assertTrue(all(b-a<=8 for a,b in d['batches']))
        self.assertEqual(len(m['definitions']),4)
        self.assertEqual(sum(x['complete'] for x in m['definitions']),3)
        self.assertIn('SWS_Dcm_00999',[x['id'] for x in m['references']])
        self.assertNotIn('SWS_Dcm_00999',d['originalIds'].values())
        self.assertNotIn('SWS_Dcm_00003',d['originalIds'].values())
        self.assertIn(0,d['skipped'])
        self.assertIn(1,d['skipped'])
        self.assertEqual(m['elements'][-1]['position']['start_row_offset_idx'],1)
        self.assertEqual(m['elements'][0]['prov'][0]['page_no'],2)
        self.assertEqual(m['groups'][0]['self_ref'],'#/groups/0')
        with self.assertRaisesRegex(ValueError,'no longer matches'):
            structured_plan(prepared['item']+'x',m,'ITEM@1')
        raw=json.loads(fixture())
        raw['body']['children'].append({'$ref':'#/texts/9999'})
        with self.assertRaisesRegex(ValueError,'child reference'):
            prepare_structured(json.dumps(raw))

    def test_saved_extraction_resume_and_review(self):
        with tempfile.TemporaryDirectory() as folder:
            vault=Vault(re.compile('NEVER_A_CREDENTIAL'),Path(folder)/'artifacts.git')
            prepared=vault.service(dict(action='doclingPreview',document=fixture()))
            uid='12345678-1234-1234-1234-123456789012'
            state=dict(project=dict(id=uid,name='Structured fixture',type='Item definition',
                       version=1),version=1,changes={},event=[],req=[dict(history=[],requests=[],
                       category='Functional',priority='Normal') for _ in range(16)],
                       pipeline=dict(prepared,approved={},history=[],attempts=0))
            head=vault.service(dict(action='save',id=uid,saved=state,expected=''))['head']
            calls=[]
            def request(q):
                calls.extend(r['id'] for r in q['sources'])
                return dict(model='fixture',digest='pin',rows={r['id']:
                    ['The system shall stop 😀.'] if 'stop 😀.' in r['text'] else
                    ['The system shall start.'] if 'shall start.' in r['text'] else []
                    for r in q['sources']})
            def checkpoint(work):
                nonlocal head
                work.s['version']+=1
                work.s['project']['version']=work.s['version']
                head=vault.service(dict(action='save',id=uid,expected=head,saved=work.snapshot()))['head']
            w=Workflow(state,request,lambda _:None,checkpoint,lambda:bool(calls))
            self.assertTrue(w.prepare(dict(cmd='start',item=prepared['item'],why='Reviewed source')))
            w.run()
            self.assertGreater(w.f['doc']['done'],0)
            self.assertLess(w.f['doc']['done'],len(w.f['doc']['batches']))
            self.assertNotIn('0',w.ap)
            loaded=vault.service(dict(action='load',id=uid))['saved']
            w=Workflow(loaded,request,lambda _:None,checkpoint)
            with self.assertRaisesRegex(ValueError,'Finish all chunks'):
                w.decide(0,'approve','Too early')
            w.prepare(dict(cmd='docResume',comment='Continue'))
            w.run()
            ids=[r.get('originalId') for r in register(w.f['doc'])]
            self.assertEqual(ids,['SWS_Dcm_00001','SWS_Dcm_00002','SWS_Dcm_00004'])
            self.assertEqual(len(calls),len(set(calls)))
            ends=list(w.f['doc']['ends'])
            w.decide(0,'reject','Review again')
            self.assertEqual(w.f['doc']['ends'],ends)
            self.assertEqual(w.f['doc']['done'],0)
            w.run()
            w.decide(0,'approve','Reviewed every candidate')
            self.assertEqual(w.next(),1)
            w.checkpoint(False)
            loaded=vault.service(dict(action='load',id=uid))['saved']
            files=project_files(loaded)
            self.assertIn('source/docling-evidence.json',files)
            self.assertTrue(any(l['relation']=='definition-candidate' for l in json.loads(files['trace/links.json'])))
            loaded['pipeline']['structuredSource']['name']='Changed'
            with self.assertRaisesRegex(ValueError,'evidence changed'):
                Workflow(loaded,request,lambda _:None,checkpoint).next()
            self.assertEqual(vault.service(dict(action='load',id=uid))['saved']['pipeline']['structuredSource']['name'],'Synthetic')


if __name__ == '__main__': unittest.main()
