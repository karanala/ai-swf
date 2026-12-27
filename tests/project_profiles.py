"""Synthetic project isolation, pinning, restore and allocation regression."""
import runpy,tempfile,uuid,unittest
from pathlib import Path

root=Path(__file__).resolve().parents[1]
app=runpy.run_path(str(root/'prototype/local.py'))
from agents.core.project_profile import key,allocation
from agents.core.architecture import allocations

class Profiles(unittest.TestCase):
    def test_restore(self):
        with tempfile.TemporaryDirectory() as d:
            v=app['Vault'](app['secret'],Path(d)/'artifacts.git')
            cfg=v.service(dict(action='profile'))['profile']
            self.assertEqual(len(cfg['agents']),12)
            for _ in range(2):
                uid=str(uuid.uuid4())
                p=dict(id=uid,name='Example board',version=1,factoryProfile=cfg)
                self.assertEqual(key(p),uid)
                saved=dict(project=p,pipeline=dict(item='',history=[],approved={}))
                h=v.service(dict(action='save',id=uid,saved=saved))['head']
            cmd=dict(action='trash',id=uid,expected=h,human=True,name=p['name'])
            for change in [dict(expected=''),dict(human=False),dict(name='wrong')]:
                with self.assertRaises(ValueError):v.service({**cmd,**change})
            v.service(cmd)
            listing=v.service(dict(action='list'))
            self.assertEqual(len(listing['projects']),1)
            self.assertEqual(listing['trash'][0]['head'],h)
            with self.assertRaises(ValueError):v.service(dict(action='load',id=uid))
            v.service(dict(cmd,action='restore'))
            self.assertEqual(v.service(dict(action='load',id=uid)),dict(saved=saved,head=h))
            p.update(version=2,factoryProfile={})
            with self.assertRaises(ValueError):v.service(dict(action='save',id=uid,expected=h,saved=saved))

    def test_bounded(self):
        rows=[dict(id=str(i),parent_ids=['P'],statement='Display matches.') for i in range(8)]
        groups=allocations(allocation(rows,'basis',6),'basis',rows)
        self.assertEqual([len(g[2]) for g in groups],[6,2])
        self.assertEqual([r for g in groups for r in g[2]],rows)

if __name__=='__main__':unittest.main()
