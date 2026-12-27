"""Synthetic feature_sync worker regression."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agents.workers.feature_sync_agent import FeatureSyncAgent

class WorkerTest(unittest.TestCase):
    def test_feature_sync(self):
        worker=FeatureSyncAgent()
        row=dict(bytes=1,sha256='a'*64)
        change=dict(previous={'removed':row,'keep':row},current={'added':row,'keep':row})
        self.assertEqual(worker.invoke(change)['paths'],['added','removed'])
        with self.assertRaises(ValueError):
            worker.invoke(dict(previous={},current={'bad':{}}))

if __name__=='__main__':
    unittest.main()
