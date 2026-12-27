"""Synthetic local state only. No inference service or product repository."""
import copy
import runpy
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

root=Path(__file__).resolve().parents[1]
a=runpy.run_path(str(root/'agents/recovery.py'))
Recovery=a['Recovery']

class Memory:
    def __init__(self):
        self.versions=[dict(project=dict(id='test',version=1,type='Stakeholder requirement'),
            version=1,req=[dict(history=[],priority='Normal',category='Functional') for _ in range(16)],
            changes={},event=[],pipeline=dict(item='The editor shall export text.',approved={},history=[],attempts=0))]
    def clean(self,args):
        pass
    def service(self,q):
        head=str(len(self.versions))
        if q['action']=='list':
            return dict(projects=[dict(project=dict(id='test'))])
        if q['action']=='load':
            return dict(head=head,saved=copy.deepcopy(self.versions[-1]))
        if q['action']=='save':
            assert q['expected']==head and q['saved']['version']==len(self.versions)+1
            self.versions.append(copy.deepcopy(q['saved']))
            return dict(head=str(len(self.versions)))
        raise AssertionError(q['action'])

class Scheduler(unittest.TestCase):
    def setUp(self):
        self.v=Memory()
        self.calls=[]
        self.runner=Recovery(self.v,'',self.infer,lambda text:None)
    def infer(self,body):
        self.calls.append(body)
        return dict(model='fixture',text='The editor shall export UTF-8.')
    def command(self,cmd,**args):
        self.runner.command(dict(cmd=cmd,id='test',expected=str(len(self.v.versions)),human=True,**args))
        if self.runner.worker:
            self.runner.worker.join(3)
            self.assertFalse(self.runner.worker.is_alive())
    def test_resume(self):
        self.assertFalse(a['eligible'](self.v.versions[0]))
        self.command('start',item='The editor shall export text.',why='Synthetic approval')
        interrupted=next(v for v in self.v.versions if v['pipeline'].get('resume'))
        self.assertFalse(self.v.versions[-1]['pipeline']['resume'])
        self.v.versions=self.v.versions[:interrupted['version']]
        self.calls.clear()
        with patch('subprocess.Popen',side_effect=AssertionError('Browser not required')):
            self.runner.run()
            self.runner.run()
        f=self.v.versions[-1]['pipeline']
        self.assertEqual(len(self.calls),1)
        self.assertEqual(f['pending']['i'],1)
        self.assertFalse(f['resume'])
        self.assertNotIn('1',f['approved'])
        self.assertEqual(set(f['approved']),{'0'})
        for kwargs in [dict(why=''),dict(why='Human review',human=False),dict(why='Review',expected='old')]:
            with self.assertRaises(ValueError):
                self.runner.command({**dict(cmd='approve',expected=str(len(self.v.versions)),human=True,id='test'),**kwargs})
        self.assertEqual(len(self.calls),1)
    def test_pause_and_restore(self):
        entered=threading.Event()
        go=threading.Event()
        def extract(body):
            entered.set()
            go.wait(3)
            self.calls.append(body)
            return dict(model='fixture',digest='pin',rows={p['id']:[p['text'].strip()] for p in body['sources']})
        self.runner.request=extract
        self.runner.command(dict(cmd='start',id='test',expected='1',human=True,why='Synthetic',
            item='The display shall show text.\n'*18))
        self.assertTrue(entered.wait(2))
        self.runner.control('pauseRecovery','test')
        go.set()
        self.runner.worker.join(3)
        self.assertEqual(self.v.versions[-1]['pipeline']['doc']['done'],1)
        self.runner.run()
        self.assertEqual(len(self.calls),1)
        self.command('docResume')
        f=self.v.versions[-1]['pipeline']
        self.assertEqual(len(self.calls),3)
        self.assertEqual(f['doc']['done'],len(f['doc']['batches']))
        self.assertFalse(f['approved'])
    def test_partial_register_recovery(self):
        def generate(q):
            if q['mode']=='extract':
                return dict(model='fixture',digest='pin',rows={r['id']:[r['text']] for r in q['sources']})
            self.calls.append(q['target']['id'])
            if len(self.calls)==1:
                self.runner.control('pauseRecovery','test')
            return dict(model='fixture',text='The system shall display the result.')
        self.runner.request=generate
        self.command('start',item='The app shall display text.\nThe app shall display icons.',why='Fixture')
        self.command('approve',why='Synthetic source approval')
        saved=self.v.versions[-1]
        self.assertEqual(saved['format'],'sets-1')
        original=copy.deepcopy(saved['pipeline']['batch']['rows'])
        self.assertEqual(len(original),1)
        self.assertEqual(self.calls,['SYS-0001'])
        paused=saved['pipeline']['batch']
        # Recreate a restart at the previous draft boundary.
        paused['pause']=False
        saved['pipeline']['resume']=True
        self.runner.run()
        after=self.v.versions[-1]['pipeline']
        self.assertEqual(self.calls,['SYS-0001','SYS-0002'])
        self.assertEqual(after['batch']['rows'][:1],original)
        self.assertEqual(after['history'],saved['pipeline']['history'])
        self.assertEqual(after['pending']['i'],1)
        self.assertNotIn('1',after['approved'])
        after['batch']['rows'][0]['links'][0]['id']='stale'
        with self.assertRaises(ValueError):
            self.command('approve',why='Must not accept a stale dependency')
        self.assertNotIn('1',self.v.versions[-1]['pipeline']['approved'])

    def test_holds(self):
        for work in [dict(pause=True),dict(tries=4)]:
            self.assertFalse(a['eligible'](dict(pipeline=dict(root='r',approved={},resume=True,batch=work))))
        self.assertTrue(a['eligible'](dict(pipeline=dict(root='r',approved={},resume=True,batch=dict(tries=1)))))
    def test_python_only(self):
        script=(root/'prototype/index.html').read_text().split('<script type="text/plain" id="engine">')[0]
        for code in ('function runStageSet','function designDraft','function applyImpact','function extractDocument',
                     'function resumeCheckpoint','function codingContext','function newImpact','function fitBranch'):
            self.assertNotIn(code,script)
        self.assertIn("gitCall('workflow'",script)

if __name__=='__main__':
    unittest.main()
