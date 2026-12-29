"""Single-machine artifact repository. No client-selected paths, commands or refs."""
import hashlib
import sqlite3
from contextlib import closing
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import threading

ROOT = Path(__file__).resolve().parents[1]/'.tn-git'/'artifacts.git'
ID = re.compile('[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}')
OID = re.compile('[0-9a-f]{40}')
STAGES = ['requirements/stakeholder','requirements/system','requirements/software',
          'design/software','design/interface','design/detailed','code/unit','tests/unit',
          'tests/software-integration','tests/system','tests/regression','design/system',
          'tests/component','tests/software','tests/system-integration','tests/validation']
LOCK = threading.RLock()

def check(ok, message='Invalid artifact request.'):
    if not ok:
        raise ValueError(message)

def encode(value):
    return json.dumps(value,sort_keys=False,ensure_ascii=False,indent=2,allow_nan=False)+'\n'

def sha(value):
    return hashlib.sha256(value.encode()).hexdigest()

def project_files(saved):
    f = saved['pipeline']
    files = {'workspace.json':encode(saved),'project.json':encode(saved['project']),
             'source/item.txt':f['item'],'reviews/decisions.json':encode(f['history']),
             'reviews/activity.json':encode(saved.get('event',[]))}
    project=saved['project']
    if project.get('codingPolicyIndex'):
        files['project_policies.json']=encode({project['id']:project['codingPolicy']})
    history = {h['id']:h for h in f['history'] if 'id' in h}
    links = []
    def write(stage, record, prefix):
        check(0<=stage<len(STAGES))
        base = prefix+STAGES[stage]
        ext = '.c' if stage==6 else '.puml' if stage in (3,4,5,11) else '.md'
        files[base+'/metadata.json'] = encode(record)
        rows = record.get('register') or [record]
        for n,row in enumerate(rows,1):
            suffix='.md' if ext=='.puml' and row.get('designFormat')=='text' else ext
            if stage==6 and row.get('language') in ('cpp17','cpp20','cpp23','c11','typescript'):
                suffix={'c11':'.c','typescript':'.ts'}.get(row['language'],'.cpp')
                files[base+'/%04d.patch.json'%n]=encode(row['patch'])
            files[base+'/%04d'%n+suffix] = row['text']
            target = record.get('id','draft')+('/'+row['id'] if 'register' in record else '')
            for link in row.get('links',record.get('sources',[])):
                links.append(dict(upstream=link['id'],downstream=target,relation=link.get('relation','input')))
            if row.get('originalId') and stage==0:
                links.append(dict(upstream=f['root']+'/'+row['originalId'],downstream=target,relation='definition-candidate'))
            for part in row.get('refs',[]):
                links.append(dict(upstream=f['root']+'/S%04d'%(part+1),downstream=target,relation='source'))
    for stage,a in f['approved'].items():
        write(int(stage),history[a] if isinstance(a,str) else a,'')
    if f.get('pending'):
        write(f['pending']['i'],f['pending'],'drafts/')
    batch = f.get('batch')
    if batch and batch['rows']:
        write(batch['i'],dict(register=batch['rows']),'drafts/')
    if f.get('structuredSource'):
        files['source/docling-evidence.json'] = encode(f['structuredSource'])
    if f.get('doc'):
        files['source/extraction.json'] = encode(f['doc'])
    files['trace/links.json'] = encode(links)
    return files

class Vault:
    def __init__(self, secret, root=ROOT):
        self.root = root.resolve()
        self.secret = secret
        self.env = dict(PATH='/usr/bin:/bin',GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL='/dev/null',
                        GIT_ALLOW_PROTOCOL='file',GIT_TERMINAL_PROMPT='0',GIT_AUTHOR_NAME='Teamingneers local writer',
                        GIT_AUTHOR_EMAIL='writer@localhost',GIT_COMMITTER_NAME='Teamingneers local writer',
                        GIT_COMMITTER_EMAIL='writer@localhost',GIT_NO_REPLACE_OBJECTS='1')
        self.root.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        if not self.root.exists():
            self.git('init','--bare','--object-format=sha1','--template=',str(self.root))
        check(self.git('rev-parse','--is-bare-repository')=='true','Local artifact repository unavailable.')

    def git(self,*args,env=None,raw=False,stdin=None):
        try:
            p = subprocess.run(['/usr/bin/git','--git-dir='+str(self.root),'-c','core.hooksPath=/dev/null',
                                '-c','core.fsmonitor=false',*args],env=env or self.env,input=stdin,
                               capture_output=True,timeout=30,check=True)
        except (OSError,subprocess.SubprocessError):
            raise ValueError('Local Git operation failed. Check free space and the current revision.') from None
        return p.stdout.decode() if raw else p.stdout.decode().strip()

    def head(self,ref):
        return self.git('for-each-ref','--format=%(objectname)',ref)

    def read(self,oid,name):
        return self.git('cat-file','blob',oid+':'+name,raw=True)

    def verify(self,oid):
        manifest = json.loads(self.read(oid,'manifest.json'))
        workspace = self.read(oid,'workspace.json')
        check(sha(workspace)==manifest['files']['workspace.json'],'Workspace digest mismatch.')
        saved=json.loads(workspace)
        expected=project_files(saved)
        check(manifest['files']=={name:sha(data) for name,data in expected.items()},'Invalid project manifest.')
        actual={}
        for line in self.git('ls-tree','-r',oid).splitlines():
            meta,name=line.split('\t',1)
            if name!='manifest.json':
                actual[name]=meta.split()[2]
        def blob(data):
            raw=data.encode()
            return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        check(actual=={name:blob(data) for name,data in expected.items()},'Tracked artifacts differ from the saved workspace.')
        return saved

    def clean(self,value,checked=None):
        if checked is None:
            checked = set()
        if isinstance(value,dict):
            for k,v in value.items():
                check(not (v and re.fullmatch(r'(?i)(password|api[_-]?key|secret|access[_-]?token|authorization|private[_-]?key)',k)),
                      'Possible credential. Git write blocked.')
                self.clean(v,checked)
        elif isinstance(value,list):
            for v in value: self.clean(v,checked)
        elif isinstance(value,str) and value not in checked:
            check(not self.secret.search(value) and (
                '://' not in value or '@' not in value or not re.search(r'(?i)https?://[^\s/]+@',value)),
                  'Possible credential. Git write blocked.')
            checked.add(value)

    def db(self):
        db=sqlite3.connect(self.root.parent/'journal.sqlite')
        db.row_factory=sqlite3.Row
        db.executescript("""
        CREATE TABLE IF NOT EXISTS events(
          seq INTEGER PRIMARY KEY, actor TEXT NOT NULL, cmd TEXT NOT NULL,
          correlation TEXT NOT NULL, phase TEXT NOT NULL, digest TEXT NOT NULL,
          ref TEXT NOT NULL, previous TEXT NOT NULL, oid TEXT NOT NULL,
          at TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(cmd,phase));
        CREATE TRIGGER IF NOT EXISTS frozen BEFORE UPDATE ON events
          BEGIN SELECT RAISE(ABORT,'immutable'); END;
        CREATE TRIGGER IF NOT EXISTS retained BEFORE DELETE ON events
          BEGIN SELECT RAISE(ABORT,'immutable'); END;
        """)
        return db

    def events(self):
        with closing(self.db()) as db:
            return [dict(r) for r in db.execute('SELECT * FROM events ORDER BY seq')]

    def held(self):
        latest={r['cmd']:r for r in self.events()}
        return {r['ref']:r for r in latest.values() if r['phase']!='complete'}

    def published(self,ref):
        check(ref not in self.held(),'Interrupted operation. Human reconciliation required.')
        head=self.head(ref)
        with closing(self.db()) as db:
            row=db.execute("SELECT oid FROM events WHERE ref=? AND phase='complete' ORDER BY seq DESC LIMIT 1",(ref,)).fetchone()
        check((row[0] if row else '')==head,'Git and journal disagree. Inspection required.')
        return head

    def publish(self,ref,old,files,subject,cmd=None,recover=False,interrupt=None,checked=None):
        with LOCK,closing(self.db()) as db:
            check(not self.git('remote'),'Remote configuration forbidden.')
            self.clean(files,checked)
            payload=encode([ref,old,files,subject])
            digest=sha(payload)
            cmd=cmd or digest
            check(re.fullmatch('[0-9a-f]{64}',cmd))
            row=db.execute('SELECT * FROM events WHERE cmd=? ORDER BY seq DESC LIMIT 1',(cmd,)).fetchone()
            pending=self.root.parent/('pending-'+cmd+'.json')
            def event(phase,oid=''):
                db.execute('INSERT INTO events(actor,cmd,correlation,phase,digest,ref,previous,oid) VALUES(?,?,?,?,?,?,?,?)',
                    ('pilot-engineer' if recover else 'local-writer',cmd,cmd[:24],phase,digest,ref,old,oid))
                db.commit()
            if row:
                check(row['digest']==digest,'Command conflict.')
                if row['phase']=='complete': return row['oid']
                check(recover,'Human recovery required.')
            else:
                check(not recover and self.published(ref)==old,'Stale Git parent.')
                pending.write_text(payload)
                event('intent')
                if interrupt: interrupt('intent')
            commit=row['oid'] if row else ''
            if not commit:
                commit=self.stage(old,dict(files),subject)
                event('staged',commit)
                if interrupt: interrupt('staged')
            check(self.git('cat-file','-t',commit)=='commit')
            if self.head(ref)!=commit:
                self.git('update-ref','--create-reflog',ref,commit,old or '0'*40)
            event('complete',commit)
            pending.unlink(missing_ok=True)
            return commit

    def recover(self,ref,cmd):
        with LOCK:
            row=self.held().get(ref)
            check(row and row['cmd']==cmd,'No matching interrupted command.')
            payload=(self.root.parent/('pending-'+cmd+'.json')).read_text()
            check(sha(payload)==row['digest'],'Recovery digest mismatch.')
            return self.publish(*json.loads(payload),cmd=cmd,recover=True)

    def stage(self,old,files,subject):
        files['manifest.json'] = encode(dict(schema=1,parent=old,files={k:sha(v) for k,v in files.items()}))
        with tempfile.TemporaryDirectory(dir=self.root.parent) as folder:
            tree = Path(folder)/'tree'
            for name,value in files.items():
                path = tree/name
                path.parent.mkdir(exist_ok=True,parents=True)
                path.write_bytes(value.encode())
            env = dict(self.env,GIT_INDEX_FILE=folder+'/index',GIT_WORK_TREE=str(tree))
            self.git('add','--all','--force','--',str(tree),env=env)
            treeid = self.git('write-tree',env=env)
            parents = ['-p',old] if old else []
            commit = self.git('commit-tree',treeid,*parents,'-m',subject)
            return commit

    def load_checkpoint(self,req):
        """Read an immutable published project revision without holding the writer lock."""
        uid=req['id']
        check(ID.fullmatch(uid),'Invalid project ID.')
        ref='refs/heads/projects/'+uid
        journal=(self.root.parent/'journal.sqlite').as_uri()+'?mode=ro'
        for _ in range(3):
            head=self.head(ref)
            check(head,'No saved Git project.')
            with closing(sqlite3.connect(journal,uri=True)) as db:
                db.execute('BEGIN')
                row=db.execute(
                    "SELECT oid,seq FROM events WHERE ref=? AND phase='complete' ORDER BY seq DESC LIMIT 1",
                    (ref,)).fetchone()
                # Only this project's outstanding intents block its read.
                pending=db.execute("""
                    SELECT 1 FROM events AS intent WHERE intent.ref=? AND intent.phase='intent'
                      AND NOT EXISTS (SELECT 1 FROM events AS done
                                     WHERE done.cmd=intent.cmd AND done.phase='complete')
                    LIMIT 1
                    """,(ref,)).fetchone()
            if row and row[0]==head and not pending and self.head(ref)==head:
                oid=req.get('revision',head)
                check(OID.fullmatch(oid),'Invalid artifact revision.')
                if oid!=head:self.git('merge-base','--is-ancestor',oid,head)
                return dict(saved=self.verify(oid),head=oid)
        # Preserve the existing reconciliation error for a genuinely held project.
        return self.service(req)

    def service(self,req):
        with LOCK:
            action = req['action']
            if action=='recover':
                check(req.get('human') is True)
                row=next((r for r in self.held().values() if r['cmd']==req['command']),None)
                check(row and row['ref'].startswith(('refs/heads/projects/','refs/heads/evidence/')))
                return dict(head=self.recover(row['ref'],row['cmd']))
            if action=='doclingPreview':
                from agents.core.structured_source import prepare_structured
                raw=req.get('document')
                check(isinstance(raw,str),'Expected Docling JSON text.')
                self.clean(raw)
                result=prepare_structured(raw)
                self.clean(result)
                return result
            if action=='profile':
                from agents.core.project_profile import profile
                return dict(profile=profile())
            if action=='list':
                projects = []
                for line in self.git('for-each-ref','--format=%(refname:short) %(objectname)','refs/heads/projects/').splitlines():
                    ref,oid = line.split()
                    projects.append(dict(project=json.loads(self.read(oid,'project.json')),head=oid))
                trash=[]
                for oid in self.git('for-each-ref','--format=%(objectname)','refs/kbuildbot-trash/').splitlines():
                    trash.append(dict(project=json.loads(self.read(oid,'project.json')),head=oid))
                return dict(projects=projects,trash=trash,held=list(self.held().values()))
            uid = req['id']
            check(ID.fullmatch(uid))
            ref = 'refs/heads/projects/'+uid
            trash='refs/kbuildbot-trash/'+uid
            if action in ('trash','restore'):
                src,dst=(ref,trash) if action=='trash' else (trash,ref)
                oid=self.head(src)
                check(oid and req.get('human') is True and req.get('expected')==oid and
                      ref not in self.held(),'Confirm the latest revision.')
                check(self.verify(oid)['project']['name']==req.get('name'),'Project name mismatch.')
                with closing(self.db()) as db:
                    row=db.execute("SELECT oid FROM events WHERE ref=? AND phase='complete' ORDER BY seq DESC LIMIT 1",(ref,)).fetchone()
                    check(row and row[0]==oid,'Git and journal disagree.')
                self.git('update-ref','--stdin',stdin=f'create {dst} {oid}\ndelete {src} {oid}\n'.encode())
                return dict(head=oid)
            check(not self.head(trash),'Restore this project from Trash first.')
            head = self.published(ref)
            if action in ('save','import'):
                saved = req['saved']
                checked=set()
                self.clean(saved,checked)
                if saved['pipeline'].get('structuredSource') and not head:
                    from agents.core.structured_source import structured_plan
                    structured_plan(saved['pipeline']['item'], saved['pipeline']['structuredSource'], 'intake')
                p = saved['project']
                check(p['id']==uid and type(p['version']) is int and p['version']>0 and p['name'].strip())
                previous_project=json.loads(self.read(head,'project.json')) if head else {}
                if p.get('factoryProfile') or head:
                    prior=previous_project.get('factoryProfile')
                    if not head:
                        from agents.core.project_profile import profile
                        prior=profile()
                    check(prior==p.get('factoryProfile'),'Project profile mismatch.')
                if head and self.verify(head)==saved:
                    return dict(head=head)
                check(head==req.get('expected',''),'Newer Git revision exists. Reopen the project before editing.')
                if action=='import':
                    check(not head,'Project already exists in Git.')
                else:
                    version = previous_project.get('version',0)
                    check(p['version']==version+1,'Project version conflict.')
                files = project_files(saved)
                oid = self.publish(ref,head,files,'Workspace revision '+str(p['version']),checked=checked)
                return dict(head=oid)
            check(head,'No saved Git project.')
            if action=='codingPolicyProject':
                body=self.read(head,'project.json')
                manifest=json.loads(self.read(head,'manifest.json'))
                check(sha(body)==manifest['files']['project.json'],'Project metadata digest mismatch.')
                project=json.loads(body)
                check(project['id']==uid,'Project metadata scope mismatch.')
                return dict(project=project,head=head)
            if action=='history':
                rows = self.git('log','-50','--format=%H %cI %s',head).splitlines()
                return dict(history=[line.split(' ',2) for line in rows],head=head,
                            tags=self.git('tag','--list','baseline/'+uid+'/*').splitlines())
            if action=='load':
                oid = req.get('revision',head)
                check(OID.fullmatch(oid))
                if oid!=head: self.git('merge-base','--is-ancestor',oid,head)
                return dict(saved=self.verify(oid),head=oid)
            if action=='baseline':
                check(head==req.get('expected') and req.get('human') is True,'Review the latest Git revision first.')
                saved = self.verify(head)
                f = saved['pipeline']
                check(f['approved'] and not f.get('impact') and not f.get('pending') and not f.get('batch'),'Complete the current review first.')
                approved = {a['id'] for a in f['history'] if a.get('cmd') in ('approve','start') and a.get('why','').strip()}
                check(all((a if isinstance(a,str) else a['id']) in approved for a in f['approved'].values()),'Missing approval record.')
                why = req['why'].strip()
                check(10<=len(why)<=800,'Explain this baseline in at least 10 characters.')
                self.clean(why)
                tag = 'baseline/'+uid+'/v'+str(saved['project']['version'])
                self.git('tag','-a',tag,head,'-F','-',stdin=('Pilot engineer · engineering baseline only\n'+why).encode())
                return dict(tag=tag)
            raise ValueError('Unknown Git operation.')

