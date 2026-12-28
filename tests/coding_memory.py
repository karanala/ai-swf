"""Exercise approved coding context using synthetic Git workspaces."""
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from agents.core.coding_memory import approved_context
from agents.core.records import metadata

APP = runpy.run_path(str(ROOT / 'prototype/local.py'))
PROJECT = '7102f2ba-31f7-47c2-ae9d-add565c1e7c5'


class CodingMemory(unittest.TestCase):
    def test_git_to_model_and_saved_citations(self):
        requirement = dict(id='SWR-0042@G2', cmd='approve', text='Read the configured sample.',
                           actor='Engineer', why='Reviewed')
        design = dict(requirement, id='LLD-0042@G5', text='Use the approved interface.')
        draft = dict(design, i=5, id='LLD-DRAFT', text='UNAPPROVED')
        payload = dict(kind='code', mode='generate',
                       coding=dict(requirement_id='SWR-0042', revision=requirement['id'], requirement=requirement['text']),
                       sources=[dict(id=design['id'], text='A condensed version')])
        with tempfile.TemporaryDirectory() as tmp:
            vault = APP['Vault'](APP['secret'], Path(tmp) / 'artifacts.git')
            saved = dict(project=dict(id=PROJECT, name='Synthetic AUTOSAR', version=1),
                         pipeline=dict(item='', history=[requirement, design],
                                       approved={'2': requirement, '5': design}, pending=draft))
            head = vault.service(dict(action='save', id=PROJECT, saved=saved))['head']
            snapshot = vault.service(dict(action='load', id=PROJECT))
            expected = approved_context(snapshot, PROJECT, payload)
            self.assertEqual(expected, approved_context(snapshot, PROJECT, payload))
            for incoming in (dict(payload, sources=[dict(id=draft['id'], text=draft['text'])]),
                             dict(payload, coding=dict(requirement_id='SWR-0042', revision=requirement['id'], requirement='Changed'))):
                with self.assertRaises(ValueError):
                    approved_context(snapshot, PROJECT, incoming)
            with self.assertRaises(ValueError):
                approved_context(snapshot, 'different-project', payload)

            def model(request, policy, project_id):
                self.assertEqual(request['sources'][0]['text'], design['text'])
                self.assertEqual(project_id, PROJECT)
                self.assertEqual(policy.path.stem, 'classic-autosar-c')
                return dict(text='C proposal', language='c11', model='synthetic')

            worker = APP['worker_request']
            with patch.dict(worker.__globals__, vault=vault, monitored_infer=model):
                result = worker(payload, project_id=PROJECT)
            citations = metadata(result)['approved_context']
            self.assertEqual(citations['revision'], head)
            self.assertEqual([row['id'] for row in citations['sources']], [design['id'], requirement['id']])
            self.assertEqual(vault.service(dict(action='load', id=PROJECT)), snapshot)

    def test_document_context_is_linked_and_used_by_typescript_worker(self):
        project = '9a7e96d5-f41e-4387-8935-25c0eb28552f'
        txt = 'Unrelated introduction. Selected specification passage.'
        root = dict(id='ITEM@1', cmd='start', actor='Engineer', why='Reviewed', text=txt)
        parts = ['Unrelated introduction. ', 'Selected specification passage.']
        history = [root]
        approvals = {}

        def stage(i, record, id_, text, upstream=(), refs=None):
            links = [dict(id=ref) for ref in upstream]
            row = dict(id=id_, text=text, links=links)
            if refs is not None:
                row['refs'] = refs
            decision = dict(id=record, cmd='approve', actor='Engineer', why='Reviewed', register=[row])
            history.append(decision)
            approvals[str(i)] = record
            return record + '/' + id_

        need = stage(0, 'NEED@1', 'STK-0001', 'Stakeholder text', refs=[1])
        system = stage(1, 'SYS@2', 'SYS-0001', 'System text', [need])
        requirement = stage(2, 'SWR@3', 'SWR-0001', 'Software requirement text', [system])
        interface = stage(4, 'ICD@4', 'ICD-0001', 'Interface contract text', [requirement])
        design = stage(5, 'LLD@5', 'LLD-0001', 'Design text', [requirement, interface])
        doc = dict(root='ITEM@1', ends=[len(parts[0]), len(txt)])
        saved = dict(project=dict(id=project, name='Synthetic Web', version=1),
                     pipeline=dict(item=txt, doc=doc, root='ITEM@1', history=history, approved=approvals))
        payload = dict(kind='code', mode='generate', sources=[dict(id=design, text='Stale preview')],
                       coding=dict(requirement_id='SWR-0001', revision='SWR@3', requirement='Software requirement text'))
        ids = [design, requirement, need, system, interface, 'ITEM@1/S0002']

        def model(request, policy, project_id):
            self.assertEqual(project_id, project)
            self.assertEqual(policy.path.stem, 'uber-web-typescript')
            self.assertEqual([row['id'] for row in request['sources']], ids)
            self.assertEqual(request['sources'][-1]['text'], parts[1])
            self.assertNotIn(parts[0], str(request))
            return dict(text='TypeScript proposal', language='typescript', model='synthetic')

        with tempfile.TemporaryDirectory() as tmp:
            vault = APP['Vault'](APP['secret'], Path(tmp) / 'artifacts.git')
            head = vault.service(dict(action='import', id=project, saved=saved))['head']
            snapshot = vault.service(dict(action='load', id=project))
            worker = APP['worker_request']
            with patch.dict(worker.__globals__, vault=vault, monitored_infer=model):
                draft = worker(payload, project_id=project)
            evidence = draft['approved_context']
            self.assertEqual(evidence['revision'], head)
            self.assertEqual([r['id'] for r in evidence['sources']], ids)
            self.assertEqual(snapshot, vault.service(dict(action='load', id=project)))
            snapshot['saved']['pipeline']['history'][1]['register'][0]['refs'] = [99]
            with self.assertRaisesRegex(ValueError, 'passage links'):
                approved_context(snapshot, project, payload)


if __name__ == '__main__':
    unittest.main()
