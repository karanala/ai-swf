"""Synthetic git worker regression."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agents.workers.git_agent import GitAgent

class WorkerTest(unittest.TestCase):
    def test_git(self):
        worker=GitAgent()
        files={'src/0001.cpp':'draft','src/private.md':'hidden','other/0002.md':'hidden'}
        self.assertEqual(worker.invoke(dict(files=files,stages=['src']))['files'],{'src/0001.cpp':b'draft'})
        files['src/0001.cpp']='Bearer fixture'
        with self.assertRaises(ValueError):
            worker.invoke(dict(files=files,stages=['src']))

if __name__=='__main__':
    unittest.main()
