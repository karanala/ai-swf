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


if __name__ == '__main__':
    unittest.main()
