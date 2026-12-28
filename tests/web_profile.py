"""Offline branching, replay, approval and tamper fixtures."""
import json,sys,runpy,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from agents.core.web import web_graph,check_receipt,review_basis
from agents.core.oem import digest
m=runpy.run_path(str(root/'tools/web_decompose.py'))
profile=m['read'](root/'agents/skills/web.json')
levels=profile['levels']
parent=dict(level='SYS.1',id='P',statement='Reader can search.')
child=dict(level='SYS.2',id='C',statement='The system shall display matches.',acceptance_criteria='Matches are shown.',parent_ids=['P'])

class Web(unittest.TestCase):
    def test_links_and_bounds(self):
        rows=[child,dict(child,id='D',statement='The system shall indicate no matches.')]
        g=web_graph([parent],rows,'SYS.2',levels)
        self.assertEqual(g['downstream']['P'],['C','D'])
        self.assertEqual(g['upstream']['TEST-C'],['C'])
        self.assertFalse(g['issues'])
        bad=web_graph([parent],[dict(child,statement='The system shall respond within 20 ms.')],'SYS.2',levels)
        self.assertTrue(bad['issues'])
        for edit in [dict(parent_ids=[]),dict(parent_ids=['missing']),dict(approved=True)]:
            with self.assertRaises(ValueError):web_graph([parent],[dict(child,**edit)],'SYS.2',levels)
        with self.assertRaises(ValueError):web_graph([parent],rows,'SYS.3',levels)
        with self.assertRaises(ValueError):web_graph([child],[dict(child,id='X',level='SYS.3',parent_ids=['C'])],'SYS.3',levels)

    def test_checkpoint_and_gate(self):
        a=dict(register=[dict(id='P',text='Reader can search.',refs=[2])])
        source=dict(approval=a,project='Demo',profile=profile,pin='fake')
        basis=digest([a,profile,'fake'])
        with tempfile.TemporaryDirectory() as tmp,patch.dict(m['work'].__globals__,approved=lambda n:('head',a),git=lambda *args:json.dumps(dict(id='demo')),api=lambda *a:self.fail('No inference before approval')):
            f=Path(tmp)/'Demo'/basis[:16]
            f.mkdir(parents=True)
            m['save'](f/'source.json',source)
            m['save'](f/'batch-0000.json',dict(basis=basis,nodes={'P':[[child['statement'],'Check </script> visibility']]}))
            m['work'](f,'next')
            self.assertFalse((f/'SYS.3.json').exists())
            self.assertFalse((f/'SYS.2.review.json').exists())
            self.assertNotIn('Check </script>',(f/'SYS.2.html').read_text())
            graph=m['read'](f/'SYS.2.trace.json')
            receipt=dict(engineer='fixture',reason='fixture',at='fixture',decision='approved',basis=review_basis(basis,graph))
            check_receipt(receipt,basis,graph)
            m['save'](f/'SYS.2.review.json',receipt)
            rows=graph['nodes']
            rows[0]['statement']='The system shall reset.'
            m['save'](f/'SYS.2.json',rows)
            with self.assertRaises(ValueError):m['work'](f,'next')
            with self.assertRaises(ValueError):m['collect'](f,a['register'],'stale')

    def test_all_levels(self):
        prev=[parent]
        for i,level in enumerate(levels[1:]):
            row=dict(child,id='N'+str(i),level=level,parent_ids=[prev[0]['id']],component='Search',
                     interface='GET',request='query',response='matches',authorization='reader',
                     error_behavior='reject',unit='filter',algorithm='compare',test_skeleton='empty query')
            graph=web_graph(prev,[row],level,levels)
            self.assertFalse(graph['issues'])
            prev=[row]
if __name__=='__main__':unittest.main()
