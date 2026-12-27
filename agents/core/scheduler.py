"""Single-worker local Git checkpoint recovery and human command routing."""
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
        self.status={'state':'Checking saved work'}
        self.stopped=threading.Event()
        self.lock=threading.RLock()
        self.worker=None
        self.scanning=False

    def start(self):
        self.scanning=True
        self.thread=threading.Thread(target=self.run,daemon=True)
        self.thread.start()

    def close(self):
        self.stopped.set()
        self.thread.join(timeout=5)
        if self.worker:
            self.worker.join(timeout=5)

    def control(self,action,uid):
        with self.lock:
            if self.status.get('id')!=uid or not uid:
                raise ValueError('Recovery state changed. Reopen the project.')
            if action=='pauseRecovery':
                self.status={**self.status,'pause':True,'state':'Pausing after current draft'}
            elif action!='checkRecovery':
                raise ValueError('Only Python can finish a running job.')
            return self.status

    def run(self):
        try:
            holds=0
            for row in self.vault.service(dict(action='list'))['projects']:
                if self.stopped.is_set():return
                uid=row['project']['id']
                try:
                    current=self.vault.service(dict(action='load',id=uid))
                    if not eligible(current['saved']):continue
                    self.launch(uid)
                    after=self.vault.service(dict(action='load',id=uid))['saved']['pipeline']
                    if after.get('error') or after.get('resume'):holds+=1
                except (ValueError,KeyError,TypeError,OSError,RuntimeError):
                    holds+=1
            self.status={'state':'Check held projects' if holds else 'Startup check complete'}
        except Exception:
            self.status={'state':'Recovery unavailable · Check local Git'}
        finally:
            self.scanning=False

    def launch(self,uid):
        self.command(dict(id=uid,cmd='resume'),startup=True)

    def command(self,args,startup=False):
        uid=args['id']
        with self.lock:
            if self.status.get('id') or (self.scanning and not startup):
                raise ValueError('Another local job is running. Wait for its checkpoint.')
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
                          lambda:self.stopped.is_set() or self.status.get('pause'))
            generate=work.prepare(args)
            if not startup:
                if generate:
                    work.f.update(resumeFormat=work.skip,resumeHint=work.guidance,error='')
                work.checkpoint(generate)
            if generate:
                self.status=dict(id=uid,state='Python generation',pause=False)
                if not startup:
                    self.worker=threading.Thread(target=self.execute,args=(work,),daemon=True)
                    self.worker.start()
        if startup and generate:
            self.execute(work)
        return dict(accepted=True)

    def execute(self,work):
        status='Waiting for human review'
        try:
            work.run()
            if work.f.get('error'):
                status='Check held project'
            elif self.status.get('pause'):
                status='Paused'
        except Exception:
            status='Checkpoint held · Inspect local Git'
        finally:
            with self.lock:
                self.status=dict(state=status)
