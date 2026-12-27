"""Synthetic impact worker regression."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agents.workers.impact_agent import ImpactAgent

class WorkerTest(unittest.TestCase):
    def test_impact(self):
        worker=ImpactAgent()
        units={0:dict(text='A'),1:dict(text='B',links=[dict(id='A')]),2:dict(text='C',links=[dict(id='B')])}
        rows=worker.invoke(dict(stage=1,units=units,ids={'A':0,'B':1},labels={i:r['text'] for i,r in units.items()}))['rows']
        self.assertEqual([r['direction'] for r in rows],['Upstream','Selected','Downstream'])
        self.assertTrue(rows[1]['manual'])

if __name__=='__main__':
    unittest.main()
