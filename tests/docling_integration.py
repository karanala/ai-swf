import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agents.core.docling_adapter import evidence_index

class EvidenceTests(unittest.TestCase):
    def test_definition_reference_and_continuation(self):
        texts = ['[SWS_Dcm_00001]', '[SWS_Dcm_CONSTR_00002] title ⌈The system shall', 'not fail.⌋', '[SWS_Dcm_00003] ⌈Incomplete']
        doc = {'texts': [dict(text=t, self_ref=str(i), label='text') for i,t in enumerate(texts)]}
        out = evidence_index(doc)
        self.assertEqual([r['text'] for r in out['elements']], texts)
        self.assertEqual(out['references'], [dict(id='SWS_Dcm_00001', ref='0')])
        self.assertEqual(out['definitions'][0]['refs'], ['1','2'])
        self.assertTrue(out['definitions'][0]['complete'])
        self.assertFalse(out['definitions'][1]['complete'])

if __name__ == '__main__': unittest.main()
