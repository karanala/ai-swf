"""Regression checks with disposable state and deterministic archives."""
import hashlib
import json
from pathlib import Path
import runpy
import tempfile
import time
import unittest
from unittest.mock import patch
import zipfile

ROOT=Path(__file__).resolve().parents[1]
runtime=runpy.run_path(str(ROOT/'replay/sync_runtime.py'))

class Watcher(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        (self.root/'dist').mkdir()

    def test_ensure_and_duplicate(self):
        with patch('subprocess.Popen') as spawn:
            runtime['ensure'](self.root)
            self.assertEqual(spawn.call_args.args[0][-1],'--watch')
            with runtime['singleton'](self.root) as acquired:
                self.assertTrue(acquired)
                runtime['ensure'](self.root)
                self.assertEqual(spawn.call_count,1)
                with runtime['singleton'](self.root) as duplicate:
                    self.assertFalse(duplicate)
                runtime['heartbeat'](self.root,'Held','Test failure')
                self.assertEqual(runtime['status'](self.root)['state'],'Held')
                with patch('time.time',return_value=time.time()+40):
                    self.assertEqual(runtime['status'](self.root)['state'],'Stale')
            self.assertEqual(runtime['status'](self.root)['state'],'Stopped')

    def test_verified_package_fallback(self):
        data=b'fixture'
        for version in (2,10):
            p=self.root/'dist'/f'teamingneers-replay-v{version}.zip'
            lock={'snapshot':p.stem,'files':{'fixture':{'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}}}
            with zipfile.ZipFile(p,'w') as z:
                z.writestr('replay/manifest.json',json.dumps(lock))
                z.writestr('fixture',data)
            Path(str(p)+'.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name)
        self.assertEqual(runtime['status'](self.root)['package']['name'],p.name)
        p.write_bytes(b'corruption')
        state=runtime['status'](self.root)
        self.assertTrue(state['invalid'])
        self.assertTrue(state['package']['name'].endswith('v2.zip'))

if __name__=='__main__':
    unittest.main()
