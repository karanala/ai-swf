"""Local-only login recovery policy with synthetic checkpoints."""
from pathlib import Path
from unittest.mock import Mock, patch
import runpy,unittest,plistlib

root=Path(__file__).resolve().parents[1]
runtime=runpy.run_path(str(root/'prototype/recovery.py'))
login=runpy.run_path(str(root/'tools/workspace_login.py'))
Recovery=runtime['Recovery']

def checkpoint(**values):
    f=dict(root='ITEM@1',approved={'0':'N'},batch=dict(i=1,rows=[],tries=1),resume=True)
    return dict(pipeline={**f,**values})

class LoginRecovery(unittest.TestCase):
    def test_registration(self):
        config=plistlib.loads(plistlib.dumps(login['config']()))
        self.assertTrue(config['RunAtLoad'] and config['KeepAlive'])
        self.assertEqual(config['ProgramArguments'][-2:], [str(root/'prototype/local.py'),'--watch'])
        self.assertNotEqual(config['Label'],'local.teamingneers.feature-sync')

    def test_holds(self):
        for changes in (dict(root=None),dict(pending={'i':1}),dict(legacySet=True),
                        dict(attempts=4),dict(batch={'tries':4}),dict(batch={'pause':True}),
                        dict(error='Rejected'),dict(resume=False),dict(error='Requirement too long.'),
                        dict(approved={},doc=dict(done=1,batches=[[0,1]])),
                        dict(approved={},doc=dict(done=0,batches=[[0,1]],pause=True))):
            self.assertFalse(runtime['eligible'](checkpoint(**changes)),changes)

    def test_resume(self):
        for changes in (dict(),dict(error='Failed to fetch'),dict(error='Local service busy. Wait for the current request.'),
                        dict(approved={},doc=dict(done=1,batches=[[0,1],[1,2]]))):
            self.assertTrue(runtime['eligible'](checkpoint(**changes)),changes)
        old=checkpoint()
        del old['pipeline']['resume']
        self.assertTrue(runtime['eligible'](old))
        old['pipeline']['batch']['tries']=0
        self.assertFalse(runtime['eligible'](old))

    def test_startup_recovery(self):
        v=Mock()
        v.service.side_effect=[
            dict(projects=[dict(project=dict(id=i)) for i in ['paused','ok','held','next']]),
            dict(head='paused',saved=checkpoint(resume=False)),
            dict(head='ok',saved=checkpoint()),
            ValueError('Journal hold'),
            dict(head='next',saved=checkpoint()),
        ]
        r=Recovery(v,'http://127.0.0.1:19552')
        workflow=Mock()
        workflow.return_value.prepare.return_value=False
        with patch.dict(r.command.__globals__, Workflow=workflow):
            r.run()
        self.assertEqual([c.args[0]['id'] for c in workflow.return_value.prepare.call_args_list],['ok','next'])
        self.assertIn('held',r.status['state'])

    def test_pause_only(self):
        r=Recovery(None,'http://127.0.0.1:19552')
        r.jobs['test']={'state':'Running'}
        self.assertFalse(hasattr(r,'claim'))
        with self.assertRaises(ValueError):r.control('pauseRecovery','other')
        self.assertTrue(r.control('pauseRecovery','test')['pause'])
        with self.assertRaises(ValueError):r.control('finishRecovery','test')
        self.assertTrue(r.control('checkRecovery','test')['pause'])

if __name__=='__main__':unittest.main()
