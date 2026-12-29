"""Exercise persisted local policy selection and policy-aware failure diagnostics."""
from pathlib import Path
import json
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from agents.core.policy_engine import available_policies, policy_for
from agents.core.supervisor import Workflow


class ProjectPolicy(unittest.TestCase):
    def test_selection_round_trips_and_conflict_names_policy(self):
        app = runpy.run_path(str(ROOT / 'prototype/local.py'))
        uid = '11111111-2222-3333-4444-555555555555'
        with tempfile.TemporaryDirectory() as folder:
            vault = app['Vault'](app['secret'], Path(folder) / 'artifacts.git')
            saved = dict(project=dict(id=uid, name='Synthetic', version=1), event=[],
                         pipeline=dict(item='', approved={}, history=[]))
            head = vault.service(dict(action='import', id=uid, saved=saved))['head']
            self.assertIsNone(policy_for(saved['project']))
            work = Workflow(saved, None, None, None)
            self.assertIn('uber-web-typescript', [row['name'] for row in available_policies()])
            with self.assertRaises(ValueError):
                work.prepare(dict(cmd='setCodingPolicy', policy='unknown'))
            self.assertFalse(work.prepare(dict(cmd='setCodingPolicy', policy='uber-web-typescript')))
            saved['project']['version'] += 1
            revision = vault.service(dict(action='save', id=uid, expected=head, saved=work.snapshot()))['head']
            self.assertEqual(json.loads(vault.read(revision,'project_policies.json')), {uid:'uber-web-typescript'})
            self.assertNotIn('project_policies.json', vault.git('ls-tree','-r','--name-only',head))
            project = vault.service(dict(action='codingPolicyProject', id=uid))['project']
            self.assertEqual(project['codingPolicy'], 'uber-web-typescript')
            self.assertEqual(policy_for(project).policy['language'], 'TypeScript')

            def conflict(*args):
                raise ValueError('Another model is active. Requested gemma4:12b; resident qwen2.5-coder:14b.')

            worker = app['worker_request']
            with patch.dict(worker.__globals__, vault=vault, monitored_infer=conflict):
                with self.assertRaisesRegex(ValueError, 'Coding policy: uber-web-typescript'):
                    worker(dict(kind='code', mode='review'), project_id=uid)

    def test_policy_change_archives_incompatible_drafts_and_guards_approval(self):
        header = dict(project=dict(id='synthetic'), event=[], pipeline=dict(
            approved={}, history=[], batch=dict(i=6, rows=[{'id': 'C-0001'}]), pending=None,
            error='Another model is active.', attempts=4))
        work = Workflow(header, None, None, None)
        self.assertFalse(work.prepare(dict(cmd='setCodingPolicy', policy='uber-web-typescript')))
        self.assertNotIn('batch', work.f)
        self.assertEqual(work.f['attempts'], 0)
        self.assertFalse(work.f['resume'])
        work.ap['6'] = {'id': 'C@1'}
        with self.assertRaisesRegex(ValueError, 'Revalidate approved code'):
            work.prepare(dict(cmd='setCodingPolicy', policy='misra_cpp2023'))


if __name__ == '__main__':
    unittest.main()
