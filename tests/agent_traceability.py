"""Synthetic traceability worker regression."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agents.workers.traceability_agent import TraceabilityAgent

class WorkerTest(unittest.TestCase):
    def test_traceability(self):
        worker=TraceabilityAgent()
        src=dict(id='A',relation='derives',text='private')
        self.assertEqual(worker.invoke(dict(sources=[src]))['links'],[dict(id='A',relation='derives')])
        with self.assertRaises(ValueError):
            worker.invoke(dict(sources=[src,src]))

if __name__=='__main__':
    unittest.main()
