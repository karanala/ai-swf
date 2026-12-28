"""Local feature publisher. Use only in a trusted development checkout."""
import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))
from agents.workers.feature_sync_agent import FeatureSyncAgent
DIFFER=FeatureSyncAgent()
LOCK = 'replay/manifest.json'
VIEWS = {
    'docs/02-architecture.md':'architecture',
    'docs/07-backlog.md':'story',
    'docs/08-plan.md':'steps',
    'docs/06-evaluation.md':'tests',
    'docs/10-cloud-replay.md':'cloud',
}
QUEUE = 'backlog/features.csv'
BEGIN = '<!-- generated:features -->'
END = '<!-- end:features -->'
SAFE = re.compile(r'[A-Za-z0-9][A-Za-z0-9_./-]*')
TEXT = {'.md','.cjs','.js','.json','.jsonl','.py','.html','.css','.csv','.txt','.command','.sh','.c','.h','.puml','.toml','.yml','.yaml'}
SECRET = re.compile(rb'-----BEGIN [A-Z ]*PRIVATE KEY-----|(?:gh[pousr]_|sk-)[a-zA-Z0-9_-]{24,}|(?:password|api_key|access_token)\s*[:=]\s*["\x27]?[a-zA-Z0-9_-]{12,}',re.I)

def require(value, message):
    if not value:
        raise ValueError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def index(source):
    return {key:{'bytes':len(data),'sha256':digest(data)} for key,data in sorted(source.items())}

def inventory(root):
    result={}
    for base,dirs,files in os.walk(root):
        rel=Path(base).relative_to(root)
        for name in list(dirs):
            if name.startswith('.') or name in ('__pycache__','node_modules') or (rel==Path('.') and name=='dist'):
                dirs.remove(name)
            else:
                require(not (Path(base)/name).is_symlink(),'Linked directory blocked')
        for name in files:
            key=(rel/name).as_posix()
            if name.startswith('.') or key==LOCK or name.endswith(('~','.pyc','.bak')):
                continue
            path=root/key
            require(SAFE.fullmatch(key) and not path.is_symlink() and path.is_file(),'Unsafe path '+key)
            require(path.suffix in TEXT,'Unregistered file type '+key)
            result[key]=path.read_bytes()
    return result

def records(src):
    rows=[]
    retired=json.loads(src['replay/retired.json'])
    archived={'features/'+code+'.json':sha for code,sha in retired.items()}
    active={k for k in src if k.startswith('features/') and k.endswith('.json')}
    require(not active.intersection(archived),'Retired identifiers cannot be reused')
    for key in sorted(active|set(archived)):
        if key in archived:
            code='F-%04d'%(len(rows)+1)
            require(key=='features/'+code+'.json' and re.fullmatch('[0-9a-f]{64}',archived[key]),'Invalid historical digest')
            rows.append(dict(id=code,retired=True,tests=[]))
            continue
        row=json.loads(src[key])
        require('retired' not in row,'Use the sealed retirement ledger')
        code='F-%04d'%(len(rows)+1)
        require(key=='features/'+code+'.json' and row.get('id')==code,'Expected '+code)
        for field in ('title','architecture','story','acceptance','cloud'):
            v=row.get(field)
            require(isinstance(v,str) and v.strip() and not re.search(r'[\r\n<>]',v) and v.strip()[0] not in '=+-@',code+' invalid '+field)
        for field in ('steps','tests','files'):
            items=row.get(field)
            require(isinstance(items,list) and items and all(isinstance(s,str) and s.strip() and not re.search(r'[\r\n<>]',s) for s in items),code+' missing '+field)
        require(all(SAFE.fullmatch(p) and '..' not in p.split('/') for p in row['files']),code+' invalid path')
        require(all(re.fullmatch(r'tests/[A-Za-z0-9_-]+\.(py|cjs)',p) for p in row['tests']),code+' invalid test')
        rows.append(row)
    require(rows,'Missing feature records')
    return rows

def render(src,rows):
    updated=dict(src)
    rows=[r for r in rows if not r.get("retired")]
    for key,field in VIEWS.items():
        text=src[key].decode()
        require(text.count(BEGIN)==text.count(END) and text.count(BEGIN)<=1,'Check markers in '+key)
        head,marker,rest=text.partition(BEGIN)
        tail=rest.partition(END)[2] if marker else '\n'
        block=[BEGIN,'## Feature updates','**Fact —** Generated from the local feature records. These additions leave the original pilot scope and approval status unchanged.']
        for r in rows:
            label='Proposal' if field in ('story','steps','cloud') else 'Fact'
            value=r[field]
            if field=='steps':
                value='Implementation sequence\n\n'+'\n'.join(f'{n}. {step}' for n,step in enumerate(value,1))
            if field=='tests':
                value='Executable checks · '+', '.join(f'[{p}](../{p})' for p in value)
            if field in ('story','steps','tests'):
                value+='\n\n**Proposal — Acceptance.** '+r['acceptance']
            code=r['id']
            block.extend([f'### [{code}](../features/{code}.json) · '+r['title'],f'**{label} —** '+value])
        updated[key]=(head.rstrip()+'\n\n'+'\n\n'.join(block+[END])+tail).encode()
    buf=io.StringIO(newline='')
    w=csv.writer(buf)
    w.writerow(['Label','ID','Title','Story','Acceptance','Tests','Cloud'])
    for r in rows:
        w.writerow(['Proposal',r['id'],r['title'],r['story'],r['acceptance'],' '.join(r['tests']),r['cloud']])
    updated[QUEUE]=buf.getvalue().encode()
    return updated

def validate(src,rows):
    require(render(src,rows)==src,'Generated views are stale')
    for r in rows:
        for test in r['tests']:
            require(src.get(test,b'').strip(),'Missing test '+test)
    for key,data in src.items():
        require(not SECRET.search(data),'Possible credential in '+key)

def prepare(src,old):
    rows=records(src)
    prev=old.get('features',[])
    require([r['id'] for r in rows[:-1]]==prev,'Add one new numbered feature record for this change')
    change=rows[-1]
    base=old['files']
    now=index(src)
    delta=set(DIFFER.invoke(dict(previous=base,current=now))['paths'])
    record='features/'+change['id']+'.json'
    ledger='replay/retired.json'
    # One migration preserves the exact feature hashes from the verified v11 snapshot.
    migration=old['snapshot']=='teamingneers-replay-v11' and change['id']=='F-0011'
    archived=set()
    if migration:
        for code,sha in json.loads(src[ledger]).items():
            key='features/'+code+'.json'
            require(key not in src and base[key]['sha256']==sha,'Unverified historical feature')
            archived.add(key)
    else:
        require(ledger not in delta,'Historical ledger is sealed')
    require(not any(k.startswith('features/') and k!=record for k in delta-archived),'Historical feature records cannot change')
    require(record in delta,'Missing new feature record')
    require(all(t in delta and t in src for t in change['tests']),'Add or update every listed regression test')
    declared=set(change['files'])
    if migration:
        removed=set(base)-set(now)
        require(sorted(digest(k.encode()) for k in removed)==change['retiredPathHashes'],'Invalid removed paths')
        declared.update(removed)
        # Generated CSV and feature blocks must match the surviving historical records.
        require(src[QUEUE]==render(src,rows[:-1])[QUEUE],'Invalid projected queue')
        delta.discard(QUEUE)
    require(bool(declared-{'README.md'}) and not (declared & (set(change['tests'])|{record,QUEUE})),'Declare implementation files separately')
    require(delta==declared|set(change['tests'])|{record},'Check changed file list: '+str(sorted(delta ^ (declared|set(change['tests'])|{record}))))
    for key in VIEWS:
        text=src[key].decode()
        if prev:
            require(BEGIN in text and END in text and render(src,rows[:-1])[key]==src[key],'Preserve generated block in '+key)
    out=render(src,rows)
    validate(out,rows)
    inventory_data=json.loads(out['docs/03-local-observations.json'])
    pins={m['model']:m['digest'] for m in inventory_data['inventory'] if m['model'] in old['models']}
    require(pins==old['models'],'Model pin change needs separate evaluation')
    new={**old,'snapshot':'teamingneers-replay-v'+str(len(rows)+1),'features':prev+[change['id']],'files':index(out)}
    out[LOCK]=(json.dumps(new,indent=2)+'\n').encode()
    return out,new['snapshot']

def atomic(path,data):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
        tmp.write(data)
    os.replace(tmp.name,path)

def publish(root):
    old_bytes=(root/LOCK).read_bytes()
    before=inventory(root)
    old=json.loads(old_bytes)
    if index(before)==old['files']:
        print('Fact — No source changes.',flush=True)
        return
    staged,name=prepare(before,old)
    dist=root/'dist'
    require(not dist.is_symlink(),'Linked dist blocked')
    dist.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        scratch=Path(folder)
        for key,data in staged.items():
            path=scratch/key
            path.parent.mkdir(exist_ok=True,parents=True)
            path.write_bytes(data)
        target=scratch/'dist'/(name+'.zip')
        target.parent.mkdir()
        subprocess.run([sys.executable,'-I','-B','replay/verify.py','--bundle',str(target)],cwd=scratch,check=True)
        with zipfile.ZipFile(target) as z:
            require(z.namelist()==sorted(staged) and all(z.read(k)==data for k,data in staged.items()),'Archive differs from tested source')
        require(before==inventory(root) and old_bytes==(root/LOCK).read_bytes(),'Source changed while checking')
        for f in (target,Path(str(target)+'.sha256')):
            dest=dist/f.name
            if dest.exists():
                require(not dest.is_symlink() and dest.read_bytes()==f.read_bytes(),'Version collision '+dest.name)
            else:
                with dest.open('xb') as handle:
                    handle.write(f.read_bytes())
        for key in [*VIEWS,QUEUE,LOCK]:
            atomic(root/key,staged[key])
    print('Fact — Published '+name+' locally.',flush=True)

def watch(root):
    runtime=runpy.run_path(str(root/'agents/sync_runtime.py'))
    with runtime['singleton'](root) as acquired:
        if not acquired:
            print('Watcher already running.',flush=True)
            return
        last=None
        state,detail='Starting',''
        print('Fact — Watching trusted checkout. Ctrl+C stops the watcher.',flush=True)
        while True:
            try:
                current=(index(inventory(root)),digest((root/LOCK).read_bytes()))
                if current!=last:
                    runtime['heartbeat'](root,'Checking')
                    time.sleep(1)
                    if current!=(index(inventory(root)),digest((root/LOCK).read_bytes())):
                        continue
                    last=current
                    publish(root)
                    state,detail='Synchronized',''
            except (ValueError,OSError,subprocess.CalledProcessError) as exc:
                state='Held'
                detail=('Verification failed' if isinstance(exc,subprocess.CalledProcessError)
                        else 'Check file access' if isinstance(exc,OSError)
                        else str(exc).split(':')[0][:110])
                print('Held — '+detail,flush=True)
            runtime['heartbeat'](root,state,detail)
            time.sleep(3)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--watch',action='store_true')
    args=parser.parse_args()
    try:
        (watch if args.watch else publish)(ROOT)
    except (ValueError,OSError,subprocess.CalledProcessError) as exc:
        sys.exit('Held — '+str(exc))
    except KeyboardInterrupt:
        pass
