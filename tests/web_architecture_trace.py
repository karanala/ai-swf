"""Keep a local SYS.3 diagram tied to all of its verified requirements."""
import runpy
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from agents.core.architecture import review_architecture,trace_plantuml
from agents.core.web import review_basis,web_graph


class ArchitectureTrace(unittest.TestCase):
    def test_all_six_inputs_and_no_source_directive(self):
        parents=[f'SYS-0001-{n:02d}' for n in range(1,7)]
        graph=dict(nodes=[dict(id='ARCH-001',component='Local calculator " @enduml !include',parent_ids=parents)])
        diagram=trace_plantuml(graph)
        self.assertEqual(diagram.count('@enduml'),1)
        self.assertNotIn('!include',diagram)
        self.assertEqual(diagram.count(' : derives from'),6)
        self.assertTrue(all(f'"{identifier}"' in diagram for identifier in parents))
        self.assertEqual(runpy.run_path(str(ROOT/'agents/runtime.py'))['diagram_source'](diagram),diagram.strip())

    def test_revised_contract_keeps_baseline_receipt_and_uses_its_own_gate(self):
        levels=['SYS.1','SYS.2','SYS.3']
        upstream=[dict(id='SYS-001',level='SYS.2',statement='Open a local file.')]
        original=[dict(id='ARCH-001',level='SYS.3',component='Browser',
                       statement='Open a local file.',acceptance_criteria='The file opens.',
                       parent_ids=['SYS-001'],interface='Browser',request='Open file',
                       response='Calculator view',authorization='Session',error_behavior='Show error')]
        graph=web_graph(upstream,original,'SYS.3',levels)
        prior=review_basis('upstream',graph)
        documents={'SYS.3.json':original,'SYS.3.review.json':dict(
            basis=prior,engineer='Fixture',reason='Reviewed',at='today',decision='approved'),
            'SYS.3.revision.json':dict(previous=prior,nodes=[dict(original[0],authorization='Open offline')])}
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            for file in documents:(folder/file).touch()
            revised,basis,receipt=review_architecture(folder,upstream,dict(levels=levels),'upstream',documents.__getitem__)
            self.assertEqual(revised['links'],graph['links'])
            self.assertEqual(revised['nodes'][0]['authorization'],'Open offline')
            self.assertEqual(documents['SYS.3.review.json']['basis'],prior)
            self.assertEqual(receipt.name,'SYS.3.revision.review.json')
            self.assertFalse(receipt.exists())
            self.assertNotEqual(review_basis(basis,revised),prior)


if __name__=='__main__':
    unittest.main()
