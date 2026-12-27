"""Synthetic requirements worker regression."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agents.workers.requirements_agent import RequirementsAgent

class WorkerTest(unittest.TestCase):
    def test_requirements(self):
        worker=RequirementsAgent()
        _,_,schema=worker.extraction_request(dict(sources=[dict(id='S1',text='Sample')]))
        self.assertEqual(schema['required'],['S1'])
        self.assertEqual(worker.checked_rows('{"S1":["It shall stop."]}',['S1'])['S1'],['It shall stop.'])
        with self.assertRaises(ValueError):
            worker.checked_rows('{"S1":["It may stop."]}',['S1'])

if __name__=='__main__':
    unittest.main()
