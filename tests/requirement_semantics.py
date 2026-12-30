"""Source-bound requirements rendering without access to a real model."""
import json
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from agents.core.document_intelligence import semantic_plan
from agents.core.records import plan, register, segments
from agents.workers.requirements_agent import RequirementsAgent


def obligation(actor, modality, action):
    return dict(evidence=f'{actor} {modality} {action}', actor=actor, modality=modality, action=action)


def record(*items, classification='normative'):
    return dict(classification=classification, obligations=list(items))


class Semantics(unittest.TestCase):
    def test_local_protocol_renders_source_words_and_preserves_alternatives(self):
        runtime = runpy.run_path(str(ROOT/'prototype/local.py'))
        exact = obligation('The facility','shall','provide a stop device either in Zone A or Zone B.')
        prohibition = obligation('The controller','must not','accept input above 20 lx during setup.')
        rows={'S1618':record(exact),'S1619':record(prohibition),'S1620':record(classification='descriptive')}
        sources=[dict(id=key,text=body) for key,body in zip(rows,[exact['evidence'],prohibition['evidence'],'A guide should be available.'])]

        def api(route,payload=None,port=None):
            if route=='ps':return {'models':[]}
            self.assertEqual(payload['format']['required'],list(rows))
            self.assertEqual(json.loads(payload['prompt'])['segments'],sources)
            return dict(done_reason='stop',prompt_eval_count=200,response=json.dumps(rows))

        with patch.dict(runtime['infer'].__globals__,ready=lambda *args:(11439,runtime['WRITER'],None),api=api):
            out=runtime['infer'](dict(kind='requirements',mode='extract',sources=sources,structuredSemantics=True))
        self.assertEqual(out['rows'],{'S1618':[exact['evidence']],
                                    'S1619':['The controller shall not accept input above 20 lx during setup.'],
                                    'S1620':[]})

    def test_unsafe_changes_hold(self):
        agent=RequirementsAgent()
        src=dict(id='S0010',text='The controller shall not accept wire input above 20 V.')
        for changed in (
            record(obligation('The safety controller','shall not','accept wire input above 20 V.')),
            record(obligation('The controller','shall','accept wire input above 20 V.')),
            record(obligation('The controller','shall not','accept wire input')),
            record(classification='descriptive'), record(classification='ambiguous'),
        ):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                agent.render_semantics(json.dumps({'S0010':changed}),[src])

    def test_advisory_context_and_incomplete_list(self):
        text='The light should reach 20 lx.\nThe target shall apply in the following areas.\n'
        doc=plan(text,'ITEM@1')
        agent=RequirementsAgent()
        def worker(req):
            self.assertEqual([row['id'] for row in req['sources']],['S0002'])
            self.assertEqual(req['context']['advisory'][0]['id'],'S0001')
            raise ValueError('fixture')
        with self.assertRaisesRegex(ValueError,'fixture'):
            agent.extract(dict(root='ITEM@1',item=text,doc=doc),worker,lambda:None,lambda:False,lambda *_:None)
        self.assertEqual(doc['rows'],[])
        incomplete=obligation('The target','shall','apply in the following areas.')
        with self.assertRaisesRegex(ValueError,'list outside'):
            agent.render_semantics(json.dumps({'S0002':record(incomplete)}),
                                   [dict(id='S0002',text=incomplete['evidence'])])


    def test_scope_exclusion_joins_across_checkpoint_boundary(self):
        text='The meter shall record readings.\nNote that the illuminance requirements do not apply to\nAVPS.\nThe monitor shall stop.'
        root='ITEM@1'
        doc=plan(text,root)
        parts=segments(text,doc)
        doc['batches']=[[0,2],[2,len(parts)]]
        offsets=list(doc['ends'])
        calls=[]
        def model(req):
            calls.append(req)
            return dict(model='fixture',digest='pin',rows={
                row['id']:[row['text'].strip()] for row in req['sources']})
        RequirementsAgent().extract(dict(root=root,item=text,doc=doc),model,lambda:None,lambda:False,lambda *_:None)
        self.assertEqual(doc['ends'],offsets)
        self.assertEqual(doc['rows'][1:3],[[],[]])
        self.assertEqual(doc['scopeExclusions'],[dict(
            text='Note that the illuminance requirements do not apply to AVPS.',
            refs=[1,2],citations=['ITEM@1/S0002','ITEM@1/S0003'])])
        self.assertEqual(calls[0]['context']['scopeExclusions'],doc['scopeExclusions'])
        self.assertEqual([r['id'] for r in calls[0]['sources']],['S0001'])
        self.assertEqual(len(register(doc)),2)


    def test_conditioned_source_is_preserved_with_separate_fields(self):
        root='ITEM@1'
        text=('For installation, the facility shall preserve the specified width and ramp angle.\n'
              'The meter shall record the reading.')
        doc=plan(text,root)
        raw=segments(text,doc)[0]
        def model(req):
            self.assertEqual([r['id'] for r in req['sources']],['S0002'])
            self.assertEqual(req['context']['preservedRequirements'][0]['evidence'],raw)
            return dict(model='fixture',digest='pin',rows={'S0002':['The meter shall record the reading.']})
        RequirementsAgent().extract(dict(root=root,item=text,doc=doc),model,lambda:None,lambda:False,lambda *_:None)
        row=doc['requirementSemantics']['S0001']
        self.assertEqual((row['applicability'],row['actor'],row['modality'],row['action']),
                         ('For installation','the facility','shall','preserve the specified width and ramp angle.'))
        self.assertEqual(row['citation'],'ITEM@1/S0001')
        self.assertEqual(doc['rows'][0],[raw.strip()])
        self.assertEqual(segments(text,doc)[0],raw)

    def test_informative_option_does_not_change_baseline(self):
        text='Detection could be reduced in an exclusive zone.\nThe detector shall cover the zone.'
        doc=plan(text,'ITEM@1')
        doc['skipped']=[0]  # Engineer decision already recorded.
        def model(req):
            self.assertEqual([r['id'] for r in req['sources']],['S0002'])
            return dict(model='fixture',digest='pin',rows={'S0002':['The detector shall cover the zone.']})
        RequirementsAgent().extract(dict(root='ITEM@1',item=text,doc=doc),model,lambda:None,lambda:False,lambda *_:None)
        self.assertEqual(doc['rows'],[[],['The detector shall cover the zone.']])

    def test_existing_bullet_checkpoint_preserves_ids_and_new_list_stays_together(self):
        text='The light shall cover the following areas:\n•\nArea A\n•\nArea B\n'
        root='ITEM@1'
        doc=plan(text,root)
        parts=segments(text,doc)
        filtered=[]
        def worker(req):
            filtered.extend(s['id'] for s in req['sources'])
            self.assertTrue(req['structuredSemantics'])
            return dict(model='fixture',digest='pin',rows={
                s['id']:[s['text'].strip()] if 'shall' in s['text'] else [] for s in req['sources']})
        RequirementsAgent().extract(dict(root=root,item=text,doc=doc),worker,lambda:None,lambda:False,lambda *_:None)
        self.assertEqual(parts,segments(text,doc))
        self.assertNotIn('S0002',filtered)
        self.assertEqual(register(doc)[0]['refs'],[0])
        self.assertEqual(segments(text,semantic_plan(text,root)),[text])

    def test_module_diagram_context_preserves_checkpoint_and_obligation(self):
        root='ITEM@1'
        text='«module»\nDsd\n«module»\nDsl\n«module»\nPduR\n\x01 \x02\nThe module shall report its state.'
        doc=plan(text,root)
        original=segments(text,doc)
        doc.update(batches=[[0,1],[1,8]],done=1,rows=[[]],comment='Diagram labels are context.')
        def model(req):
            self.assertEqual([row['id'] for row in req['sources']],['S0008'])
            self.assertEqual(req['comment'],'Diagram labels are context.')
            return dict(model='fixture',digest='pin',rows={'S0008':['The module shall report its state.']})
        RequirementsAgent().extract(dict(root=root,item=text,doc=doc),model,lambda:None,lambda:False,lambda *_:None)
        self.assertEqual(original,segments(text,doc))
        self.assertEqual(doc['rows'],[[]]*7+[['The module shall report its state.']])
        self.assertEqual(doc['diagramContext']['S0003']['citation'],'ITEM@1/S0003')
        self.assertEqual(register(doc)[0]['refs'],[7])


    def test_pdf_control_only_batch_preserves_source_and_checkpoint(self):
        root='ITEM@1'
        text='\x03 \x04\n\x02\n\x0e\nThe module shall report state.\x05\n'
        doc=plan(text,root)
        original=segments(text,doc)
        doc['batches']=[[0,3],[3,4]]
        seen=[]
        saved=[]
        def model(req):
            seen.extend(req['sources'])
            return dict(model='fixture',digest='pin',rows={'S0004':['The module shall report state.']})
        RequirementsAgent().extract(dict(root=root,item=text,doc=doc),model,
                                    lambda:saved.append((doc['done'],len(doc['rows']))),
                                    lambda:False,lambda *_:None)
        self.assertEqual(segments(text,doc),original)
        self.assertEqual(saved[0],(1,3))
        self.assertEqual(seen,[dict(id='S0004',text=original[3])])
        self.assertEqual(doc['rows'],[[],[],[],['The module shall report state.']])
        self.assertEqual(doc['pdfControlContext']['S0003']['citation'],'ITEM@1/S0003')
        self.assertEqual(register(doc)[0]['refs'],[3])

    def test_split_diagram_signature_keeps_both_citations(self):
        root='ITEM@1'
        text=('Controller_CopyData(ReturnType, ChannelId,\n'
              'BufferInfo*, const RetryInfo*):\n'
              'ReturnType\n'
              'The controller shall update its state.')
        doc=plan(text,root)
        original=segments(text,doc)
        doc['batches']=[[0,1],[1,4]]
        def model(req):
            self.assertEqual([row['id'] for row in req['sources']],['S0004'])
            return dict(model='fixture',digest='pin',
                        rows={'S0004':['The controller shall update its state.']})
        RequirementsAgent().extract(dict(root=root,item=text,doc=doc),model,
                                    lambda:None,lambda:False,lambda *_:None)
        self.assertEqual(segments(text,doc),original)
        self.assertEqual(doc['rows'],[[],[],[],['The controller shall update its state.']])
        self.assertEqual(doc['diagramContext']['S0002']['citations'],
                         ['ITEM@1/S0001','ITEM@1/S0002','ITEM@1/S0003'])


if __name__=='__main__':
    unittest.main()
