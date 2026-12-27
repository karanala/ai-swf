"""Synthetic chat worker regression."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agents.workers.chat_agent import ChatAgent

class WorkerTest(unittest.TestCase):
    def test_chat(self):
        worker=ChatAgent()
        system=worker.invoke(dict(context='Page A. '))['system']
        self.assertIn('Page A.',system)
        self.assertIn('Cite supplied IDs',system)
        with self.assertRaises(ValueError):
            worker.invoke(dict(context=''))

if __name__=='__main__':
    unittest.main()
