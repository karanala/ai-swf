"""Offline concurrency tests with isolated synthetic project stores."""
import copy
import threading
import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from python_scheduler import Memory, Recovery

class MultiVault:
    def __init__(self):
        self.stores={uid:Memory() for uid in ('a','b','c','d')}
        for uid,store in self.stores.items():store.versions[0]['project']['id']=uid
        self.lock=threading.RLock()
    def clean(self,args):pass
    def service(self,q):
        with self.lock:
            if q['action']=='list':return dict(projects=[dict(project=dict(id=uid)) for uid in self.stores])
            return self.stores[q['id']].service(q)

class Parallel(unittest.TestCase):
    def test_capacity_and_isolation(self):
        vault=MultiVault(); entered=threading.Barrier(4); release=threading.Event()
        def infer(body):
            entered.wait(5)
            release.wait(5)
            return dict(model='fixture',text='The editor shall export UTF-8.')
        runner=Recovery(vault,'',infer,lambda text:None)
        def start(uid):runner.command(dict(id=uid,cmd='start',expected='1',human=True,why='Fixture',item='The editor shall export text.'))
        try:
            for uid in 'abc':start(uid)
            entered.wait(5)
            self.assertEqual(set(runner.status['ids']),set('abc'))
            with self.assertRaises(ValueError):start('d')
            with self.assertRaises(ValueError):start('a')
            runner.control('pauseRecovery','a')
            self.assertTrue(runner.project_status('a')['pause'])
            self.assertFalse(runner.project_status('b')['pause'])
            workers=list(runner.workers.values())
        finally:
            release.set();runner.close()
        for worker in workers:self.assertFalse(worker.is_alive())
        self.assertFalse(runner.status['ids'])
        for uid in 'abc':self.assertGreater(len(vault.stores[uid].versions),1)
        self.assertEqual(len(vault.stores['d'].versions),1)
    def test_external_reservations(self):
        runner=Recovery(MultiVault(),'')
        for uid in 'abc':runner.reserve_external(uid)
        with self.assertRaises(ValueError):runner.reserve_external('d')
        runner.release_external('a');runner.reserve_external('d')
        self.assertEqual(set(runner.status['ids']),set('bcd'))

if __name__=='__main__':unittest.main()
