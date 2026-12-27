"""Local synthetic grouped architecture and approval gates."""
import sys,json,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agents.core.architecture import grouped,allocations
from agents.core.browser_review import ROOT,candidate,decide,digest

class Architecture(unittest.TestCase):
    def test_grouped(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            read=lambda path:json.loads(path.read_text())
            save=lambda path,data:path.write_text(json.dumps(data))
            profile=read(ROOT/'skills/web.json')
            a=dict(cmd='approve',id='A',register=[dict(id='P',text='Read.',refs=[0])])
            saved=dict(project=dict(name='Demo',id='demo'),pipeline=dict(history=[a],approved={'0':'A'}))
            folder=base/'Demo'/digest([a,profile,'fixture'])[:16]
            folder.mkdir(parents=True)
            source=dict(project='Demo',approval=a,profile=profile,pin='fixture',model='local')
            save(folder/'source.json',source)
            rows=[dict(id=k,level='SYS.2',statement='The system shall display '+k+'.',parent_ids=['P'],acceptance_criteria='Visible') for k in ['A','B']]
            save(folder/'SYS.2.json',rows)
            with self.assertRaises(ValueError):candidate(saved,base,'SYS.3')
            receipt,data=candidate(saved,base)
            req=dict(id='demo',basis=data['basis'],human=True,engineer='Reviewer',reason='Synthetic',confirm='APPROVE SYS.2')
            decide(saved,req,base)
            basis=digest(read(receipt))
            group=dict(component='Console',responsibility='Display',parent_ids=['A','B'],style='compact')
            plan=dict(basis=basis,groups=[group])
            with self.assertRaises(ValueError):allocations(plan,'stale',rows)
            with self.assertRaises(ValueError):allocations(plan,basis,rows+[dict(id='C')])
            save(folder/'SYS.3.plan.json',plan)
            def api(route,body=None):
                if route in ('tags','ps'):return dict(models=[dict(name='local',digest='fixture')])
                self.assertEqual([v[0] for v in json.loads(body['prompt'])['inputs']],['A','B'])
                return dict(done_reason='stop',response=json.dumps({k:'example' for k in body['format']['required']}))
            proposals=grouped(folder,source,rows,basis,api,read,save)
            self.assertEqual(proposals,grouped(folder,source,rows,basis,self.fail,read,save))
            import hashlib
            files=dict(name='display',title='Display')
            for ext,raw in [('puml',b'@startuml\nA -> B\n@enduml'),('svg',b'<svg/>')]:
                (folder/'architecture-proposals'/('display.'+ext)).write_bytes(raw)
                files[ext]=hashlib.sha256(raw).hexdigest()
            proposals[0]['views']=[files]
            save(folder/'SYS.3.json',proposals)
            save(folder/'SYS.3.source.json',dict(basis=basis))
            path,data=candidate(saved,base,'SYS.3')
            self.assertEqual(data['graph']['upstream']['ARCH-001'],['A','B'])
            self.assertEqual(data['graph']['downstream']['A'],['ARCH-001'])
            self.assertEqual(data['views'][0]['title'],'Display')
            picture=folder/'architecture-proposals/display.svg'
            picture.write_bytes(b'changed')
            with self.assertRaises(ValueError):candidate(saved,base,'SYS.3')
            picture.write_bytes(b'<svg/>')
            req.update(level='SYS.3',basis=data['basis'])
            with self.assertRaises(ValueError):decide(saved,req,base)
            self.assertFalse(path.exists())
            decide(saved,dict(req,confirm='APPROVE SYS.3'),base)
            self.assertTrue(candidate(saved,base,'SYS.3')[1]['approved'])
            self.assertFalse((folder/'SWE.1.json').exists())
            save(receipt,dict(read(receipt),reason='Changed'))
            with self.assertRaises(ValueError):candidate(saved,base,'SYS.3')
if __name__=='__main__':unittest.main()
