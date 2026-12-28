"""Verify checkpoint scan reuse, ordering and recovery in disposable local Git."""
import copy
import re
import runpy
import tempfile
import unittest
from pathlib import Path

Vault = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'prototype/vault.py'))['Vault']
UID = '11111111-1111-1111-1111-111111111111'


class Checkpoints(unittest.TestCase):
    def test_saved_progress_and_revalidation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'artifacts.git'
            vault = Vault(re.compile('SYNTHETIC-CREDENTIAL'), path)
            saved = dict(project=dict(id=UID, name='Fixture', version=1), pipeline=dict(
                item='One. Two.', history=[], approved={},
                doc=dict(ends=[5, 9], batches=[[0, 1], [1, 2]], rows=[['First.']], done=1)))
            def save(state, head=''):
                return vault.service(dict(action='save', id=UID, expected=head, saved=state))['head']
            first = save(saved)
            second = copy.deepcopy(saved)
            second['project']['version'] = 2
            second['pipeline']['doc'].update(done=2, rows=[['First.'], ['Second.']])
            head = save(second, first)
            self.assertEqual(save(second, first), head)
            restored = Vault(vault.secret, path).service(dict(action='load', id=UID))
            self.assertEqual(restored['saved'], second)
            self.assertEqual(restored['saved']['pipeline']['approved'], {})
            self.assertEqual(vault.verify(first), saved)
            bad = copy.deepcopy(second)
            bad['project']['version'] = 3
            bad['pipeline']['doc']['rows'][1] = ['SYNTHETIC-CREDENTIAL']
            with self.assertRaises(ValueError):
                save(bad, head)
            self.assertEqual(vault.service(dict(action='load', id=UID))['head'], head)


if __name__ == '__main__':
    unittest.main()
