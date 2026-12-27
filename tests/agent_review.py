"""Synthetic review worker regression."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agents.workers.review_agent import ReviewAgent

class WorkerTest(unittest.TestCase):
    def test_review(self):
        worker=ReviewAgent()
        system=worker.invoke(dict(criteria='Check trace.'))['system']
        self.assertIn('Check trace.',system)
        self.assertIn('Do not rewrite',system)
        with self.assertRaises(ValueError):
            worker.invoke(dict(criteria='Check trace.'),approve=lambda:True)

if __name__=='__main__':
    unittest.main()
