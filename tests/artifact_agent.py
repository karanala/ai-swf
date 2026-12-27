from pathlib import Path
import runpy, tempfile, unittest
from unittest.mock import Mock, patch

a=runpy.run_path(str(Path(__file__).resolve().parents[1]/'tools/artifact_agent.py'))
uid='00000000-0000-4000-8000-000000000001'
ref='refs/heads/teamingneers/'+uid
prefix='artifacts/'+uid+'/'
def sample():
    return dict(project=dict(id=uid),pipeline=dict(item='PRIVATE INPUT',history=[],root='source',
        approved={str(i):dict(id='a'+str(i),text='sample '+str(i)) for i in (0,3,6,7)},
        pending=dict(i=9,text='draft only')))

class Agent(unittest.TestCase):
    def test_auth_messages(self):
        for raw, expected in [(b'remote: Invalid username or token. Password authentication is not supported.', 'rejected'),
                              (b'remote: Write access to repository not granted. 403', 'denied'),
                              (b'could not read Username: terminal prompts disabled', 'unavailable')]:
            with patch('subprocess.run',return_value=Mock(returncode=1,stderr=raw+b' PRIVATE_SENTINEL')):
                with self.assertRaisesRegex(ValueError, expected) as err:
                    a['git']('.', 'push', '--dry-run')
                self.assertNotIn('PRIVATE_SENTINEL',str(err.exception))

    def test_unattended_probe(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d,'config.json').write_text(a['json'].dumps(dict(project=uid)))
            fake=Mock(return_value='existing')
            with patch.dict(a['main'].__globals__,STORE=Path(d),git=fake):
                a['main'](['sign-in'])
            first,second=fake.call_args_list[-2:]
            self.assertEqual(first.args[1:],('push','--dry-run',a['REMOTE'],'FETCH_HEAD:'+ref))
            self.assertEqual(first.args,second.args)
            self.assertTrue(first.kwargs['interactive'])
            self.assertFalse(second.kwargs.get('interactive',False))

    def test_selection(self):
        data=sample()
        files=a['select'](data)
        self.assertEqual(set(files),{'requirements/stakeholder/0001.md','design/software/0001.puml',
                                    'code/unit/0001.c','tests/unit/0001.md'})
        self.assertNotIn(b'PRIVATE',b''.join(files.values()))
        data['pipeline']['approved']['6']['text']='Bearer '+'x'*20
        with self.assertRaises(ValueError):a['select'](data)

    def test_observation(self):
        vault=Mock()
        vault.verify.return_value=sample()
        vault.published.return_value='a'
        cfg=dict(project=uid,drafts=False,publish=False)
        send=Mock(return_value='hash')
        state=a['tick'](vault,cfg,{},send)
        send.assert_not_called()
        state=a['tick'](vault,dict(cfg,publish=True),state,send)
        vault.published.return_value='b'
        vault.verify.return_value['pipeline']['pending']['text']='changed'
        a['tick'](vault,dict(cfg,publish=True),state,send)
        send.assert_called_once()
        vault.published.side_effect=ValueError
        with self.assertRaises(ValueError):a['tick'](vault,cfg,state,send)

    def test_transport(self):
        with tempfile.TemporaryDirectory() as d:
            def g(*args):
                return a['git'](d,*args,offline=True)
            g('init','-b','main','--template=','.')
            Path(d,'README').write_text('original')
            g('add','README')
            g('commit','-m','initial')
            original=g('rev-parse','HEAD')
            def push(files,prev=None):
                return a['send'](files,uid,prev,d,True)
            files=a['select'](sample())
            first=push(files)
            self.assertEqual(push(files,first),first)
            files.pop('code/unit/0001.c')
            files['tests/unit/0001.md']=b'updated'
            second=push(files,first)
            self.assertNotEqual(first,second)
            self.assertEqual(g('show',ref+':'+prefix+'tests/unit/0001.md'),'updated')
            self.assertNotIn('code/unit',g('ls-tree','-r','--name-only',ref))
            self.assertEqual(g('show',ref+':README'),'original')
            self.assertEqual(g('rev-parse','main'),original)
            with self.assertRaises(ValueError):push({},first)
            self.assertEqual(g('ls-tree','-r','--name-only',push({},second)),'README')
if __name__=='__main__': unittest.main()
