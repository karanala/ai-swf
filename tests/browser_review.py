"""Synthetic local web approval. Never opens a real project."""
import sys,json,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agents.core.browser_review import ROOT,candidate,decide,digest

class BrowserReview(unittest.TestCase):
    def test_revision(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            profile=json.loads((ROOT/'skills/web.json').read_text())
            a=dict(cmd='approve',id='A',register=[dict(id='P',text='Read.',refs=[0])])
            saved=dict(project=dict(name='Demo',id='demo'),pipeline=dict(history=[a],approved={'0':'A'}))
            folder=base/'Demo'/digest([a,profile,'fixture'])[:16]
            folder.mkdir(parents=True)
            (folder/'source.json').write_text(json.dumps(dict(project='Demo',approval=a,profile=profile,pin='fixture')))
            rows=[dict(id='S',level='SYS.2',statement='The system shall display text.',parent_ids=['P'],acceptance_criteria='Visible')]
            path=folder/'SYS.2.json'
            path.write_text(json.dumps(rows))
            receipt,data=candidate(saved,base)
            req=dict(id='demo',basis=data['basis'],human=True,engineer='Reviewer',reason='Synthetic',confirm='APPROVE SYS.2')
            for patch in [dict(id='other'),dict(human=False),dict(confirm=''),dict(basis='stale')]:
                with self.assertRaises(ValueError):decide(saved,dict(req,**patch),base)
            self.assertFalse(receipt.exists())
            import runpy,io
            from unittest.mock import Mock,patch
            app=runpy.run_path(str(ROOT/'runtime.py'))
            handler=app['Handler'].do_POST
            request=Mock()
            body=json.dumps(dict(req,action='approveWeb')).encode()
            request.path='/artifacts'
            request.headers={'Host':app['ORIGIN'][7:],'Origin':app['ORIGIN'],'Content-Type':'application/json',
                             'Content-Length':str(len(body)),'X-TN-Session':app['SESSION']}
            request.rfile=io.BytesIO(body)
            vault=Mock()
            vault.service.return_value=dict(saved=saved)
            with patch.dict(handler.__globals__,vault=vault),patch('agents.core.browser_review.decide',side_effect=lambda s,r:decide(s,r,base)):
                handler(request)
            request.reply.assert_called_once_with(200,dict(approved=True))
            self.assertTrue(candidate(saved,base)[1]['approved'])
            request.reset_mock()
            body=json.dumps(dict(id='demo',action='load')).encode()
            request.headers['Content-Length']=str(len(body))
            request.rfile=io.BytesIO(body)
            vault.load_checkpoint.return_value=dict(saved=saved,head='fixture')
            recovery=Mock()
            recovery.project_status.return_value=dict(state='Idle')
            with patch.dict(handler.__globals__,vault=vault,recovery=recovery),patch(
                    'agents.core.browser_review.candidate',side_effect=lambda s:candidate(s,base)):
                handler(request)
            status,result=request.reply.call_args.args
            self.assertEqual(status,200)
            self.assertTrue(result['webReview']['approved'])
            self.assertEqual(result['webReview']['requirements'],[
                {k:rows[0][k] for k in ('id','statement','acceptance_criteria','parent_ids')}])
            with self.assertRaises(ValueError):decide(saved,req,base)
            self.assertFalse((folder/'SYS.3.json').exists())
            rows[0]['statement']='The system shall export text.'
            path.write_text(json.dumps(rows))
            with self.assertRaises(ValueError):candidate(saved,base)
if __name__=='__main__':unittest.main()
