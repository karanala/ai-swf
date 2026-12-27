"""Bounded multi-project local Git checkpoint recovery and human command routing."""
import threading
from .supervisor import Workflow

TRANSIENT=('Failed to fetch','Load failed','NetworkError','Local service busy.',
           'Local Ollama unavailable','Another model is active.','Private model is still unloading.')

def eligible(saved):
    f=saved['pipeline']
    doc=f.get('doc') or {}
    batch=f.get('batch') or {}
    extracting=bool(doc and '0' not in f['approved'])
    work=doc if extracting else batch
    if f.get('impact'):
        return f.get('resume') is True and not f['impact'].get('pause')
    if (not f.get('root') or f.get('pending') or f.get('legacySet') or work.get('pause')
            or f.get('attempts',0)>=4 or work.get('tries',0)>=4):
        return False
    if extracting and doc['done']>=len(doc['batches']):
        return False
    err=f.get('error') or ''
    if err and not err.startswith(TRANSIENT):
        return False
    # Older snapshots lack explicit intent. Only recover an unfinished, started unit.
    return f.get('resume',bool(work and (work.get('tries') or err))) is True

class Recovery:
    """Serialize Git transitions and run generation off the HTTP request thread."""
    def __init__(self,vault,origin,request=None,render=None):
        self.vault=vault
        self.request=request
        self.render=render
        self._state="Checking saved work"
        self.jobs={}
        self.workers={}
        self.external=set()
        self.capacity=3
        self.stopped=threading.Event()
        self.lock=threading.RLock()
        self.changed=threading.Condition(self.lock)
        self.worker=None
        self.scanning=False

    def start(self):
        self.scanning=True
        self.thread=threading.Thread(target=self.run,daemon=True)
        self.thread.start()

    @property
    def status(self):
        with self.lock:
            ids=list(self.jobs)+sorted(self.external)
            return dict(state=f'{len(ids)} active projects' if ids else self._state,
                        id=ids[0] if ids else None, ids=ids)

    def project_status(self,uid):
        with self.lock:
            return dict(self.jobs.get(uid,dict(state='Idle')), id=uid if uid in self.jobs else None)

    def active(self,uid):
        with self.lock:
            return uid in self.jobs or uid in self.external

    def reserve_external(self,uid):
        with self.lock:
            if self.active(uid) or len(self.jobs)+len(self.external)>=self.capacity:
                raise ValueError('Project busy or three active projects reached. Retry later.')
            self.external.add(uid)

    def release_external(self,uid):
        with self.changed:
            self.external.discard(uid)
            self.changed.notify_all()

    def close(self):
        self.stopped.set()
        with self.changed:self.changed.notify_all()
        if hasattr(self,'thread'):self.thread.join(timeout=5)
        with self.lock:workers=list(self.workers.values())
        for worker in workers:worker.join(timeout=5)

    def control(self,action,uid):
        with self.lock:
            if uid not in self.jobs:
                raise ValueError('Recovery state changed. Reopen the project.')
            if action=='pauseRecovery':
                self.jobs[uid].update(pause=True,state='Pausing after current draft')
            elif action!='checkRecovery':
                raise ValueError('Only Python can finish a running job.')
            return self.project_status(uid)

    def run(self):
        try:
            for row in self.vault.service(dict(action='list'))['projects']:
                uid=row['project']['id']
                with self.changed:
                    self.changed.wait_for(lambda:self.stopped.is_set() or len(self.jobs)+len(self.external)<self.capacity)
                    if self.stopped.is_set():return
                    try:
                        if not self.active(uid):self.launch(uid)
                    except (ValueError,KeyError,TypeError,OSError,RuntimeError):
                        self._state='Check held projects'
            with self.changed:
                self.changed.wait_for(lambda:self.stopped.is_set() or not self.jobs)
                if self._state=='Checking saved work':self._state='Startup check complete'
        except Exception:
            self._state='Recovery unavailable · Check local Git'
        finally:
            self.scanning=False

    def launch(self,uid):
        self.command(dict(id=uid,cmd='resume'),startup=True)

    def command(self,args,startup=False):
        uid=args['id']
        with self.lock:
            if self.stopped.is_set() or self.active(uid) or len(self.jobs)+len(self.external)>=self.capacity:
                raise ValueError('Project busy or three active projects reached. Retry later.')
            loaded=self.vault.service(dict(action='load',id=uid))
            head=loaded['head']
            saved=loaded['saved']
            if startup:
                if not eligible(saved):return
            elif args.get('expected')!=head or args.get('human') is not True or args.get('cmd')=='resume':
                raise ValueError('Review the current project revision before continuing.')
            self.vault.clean(args)
            def save(work):
                nonlocal head
                version=saved['project']['version']+1
                saved['project']['version']=saved['version']=version
                result=self.vault.service(dict(action='save',id=uid,expected=head,saved=work.snapshot()))
                head=result['head']
            work=Workflow(saved,self.request,self.render,save,
                          lambda:self.stopped.is_set() or self.project_status(uid).get('pause'))
            generate=work.prepare(args)
            if not startup:
                if generate:
                    work.f.update(resumeFormat=work.skip,resumeHint=work.guidance,error='')
                work.checkpoint(generate)
            if generate:
                self.jobs[uid]=dict(id=uid,state='Python generation',pause=False)
                self.worker=threading.Thread(target=self.execute,args=(uid,work),daemon=True)
                self.workers[uid]=self.worker
                self.worker.start()
        return dict(accepted=True)

    def execute(self,uid,work):
        status='Waiting for human review'
        try:
            work.run()
            if work.f.get('error'):
                status='Check held project'
            elif self.project_status(uid).get('pause'):
                status='Paused'
        except Exception:
            status='Checkpoint held · Inspect local Git'
        finally:
            with self.changed:
                self.jobs.pop(uid,None)
                self.workers.pop(uid,None)
                self._state=status
                self.changed.notify_all()
