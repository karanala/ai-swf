"""Browser project reads stay independent of another project's checkpoint writes."""
import io
import json
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from prototype.vault import LOCK


class CheckpointLoad(unittest.TestCase):
    def test_browser_reads_while_write_gates_are_held(self):
        app = runpy.run_path(str(ROOT / 'agents/runtime.py'))
        handler = app['Handler'].do_POST
        ids = ['11111111-2222-3333-4444-555555555555', '11111111-2222-3333-4444-555555555556']
        with tempfile.TemporaryDirectory() as tmp:
            vault = app['Vault'](app['secret'], Path(tmp) / 'artifacts.git')
            for uid in ids:
                saved = dict(project=dict(id=uid, name='Fixture', version=1),
                             pipeline=dict(item='', history=[], approved={}))
                vault.service(dict(action='import', id=uid, saved=saved))
            first = vault.service(dict(action='load', id=ids[0]))
            with patch.object(vault, 'stage', side_effect=ValueError('interrupted')):
                second = vault.service(dict(action='load', id=ids[1]))
                second['saved']['project']['version'] += 1
                with self.assertRaisesRegex(ValueError, 'interrupted'):
                    vault.service(dict(action='save', id=ids[1], expected=second['head'], saved=second['saved']))
            request = Mock()
            body = json.dumps(dict(action='load', id=ids[0])).encode()
            request.path = '/artifacts'
            request.headers = {'Host': app['ORIGIN'][7:], 'Origin': app['ORIGIN'],
                               'X-TN-Session': app['SESSION'], 'Content-Type': 'application/json',
                               'Content-Length': str(len(body))}
            request.rfile = io.BytesIO(body)
            recovery = Mock()
            recovery.project_status.return_value = {'state': 'Idle'}
            with patch.dict(handler.__globals__, vault=vault, recovery=recovery):
                with ThreadPoolExecutor() as pool:
                    with LOCK, app['artifact_gate']:
                        pool.submit(handler, request).result(timeout=5)
            request.reply.assert_called_once_with(200, dict(first, recovery={'state': 'Idle'}, webReview=None))
            with self.assertRaisesRegex(ValueError, 'Interrupted operation'):
                vault.load_checkpoint(dict(action='load', id=ids[1]))


if __name__ == '__main__':
    unittest.main()
