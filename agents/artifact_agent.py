"""Separate, opt-in Git transport for a single project's artifact text."""
import fcntl, hashlib, json, os, plistlib, re, runpy, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V = runpy.run_path(str(ROOT/'prototype/vault.py'))
MAC = runpy.run_path(str(ROOT/'tools/workspace_login.py'))
REMOTE = 'https://github.com/karanala/AI-ADAS.git'
STORE = ROOT/'.tn-git'/'outbound'
LABEL = 'local.teamingneers.artifacts'
PLIST = MAC['PLIST'].with_name(LABEL+'.plist')
JOB = MAC['DOMAIN']+'/'+LABEL
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))
from agents.workers.git_agent import GitAgent, SECRET
SELECTOR=GitAgent()
check = V['check']

def select(saved):
    return SELECTOR.invoke(dict(files=V['project_files'](saved),stages=V['STAGES']))['files']

def write(path, obj):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,indent=2)+'\n')
    tmp.replace(path)

def git(folder, *args, offline=False, data=None, interactive=False):
    env = dict(PATH='/usr/bin:/bin', HOME=str(Path.home()), GIT_CONFIG_NOSYSTEM='1',
               GIT_CONFIG_GLOBAL='/dev/null', GIT_ALLOW_PROTOCOL='file' if offline else 'https',
               GIT_TERMINAL_PROMPT='1' if interactive else '0', GIT_AUTHOR_NAME='Teamingneers',
               GIT_AUTHOR_EMAIL='agent@localhost', GIT_COMMITTER_NAME='Teamingneers',
               GIT_COMMITTER_EMAIL='agent@localhost')
    result = subprocess.run(['/usr/bin/git','-c','core.hooksPath=/dev/null','-c','credential.helper=osxkeychain',
          '-c','credential.useHttpPath=true','-c','http.followRedirects=false','-c','commit.gpgSign=false',*args],
          cwd=folder, env=env, capture_output=True, input=data, timeout=120)
    if result.returncode:
        error = result.stderr.lower()
        if re.search(b'invalid username|bad credentials|authentication failed|401|invalid token', error):
            raise ValueError('GitHub rejected the credentials. Check the token, expiration and account. Paste the token alone, not a password.')
        if re.search(b'403|write access|permission .* denied', error):
            raise ValueError('GitHub denied access. Check resource owner karanala, selected repository AI-ADAS, Contents read and write, and any account restrictions.')
        if re.search(b'terminal prompts disabled|could not read username|could not read password|keychain', error):
            raise ValueError('GitHub credentials unavailable to the agent. Run Connect-ADAS.command in Terminal and allow Keychain access.')
        if b'repository not found' in error:
            raise ValueError('GitHub cannot find AI-ADAS for this account. Check the repository selection.')
        raise ValueError('Git operation failed. Check connectivity and branch rules.')
    return result.stdout.decode().strip()

def send(files, uid, previous, remote=REMOTE, offline=False):
    check(V['ID'].fullmatch(uid) and (offline or remote==REMOTE))
    branch='refs/heads/teamingneers/'+uid
    prefix='artifacts/'+uid+'/'
    with tempfile.TemporaryDirectory() as td:
        def g(*args, **kw):
            return git(td,*args,offline=offline,**kw)
        g('init','--bare','--template=','.')
        refs={r:h for h,r in (line.split() for line in g('ls-remote',remote,'refs/heads/main',branch).splitlines())}
        base=refs.get(branch,refs.get('refs/heads/main'))
        check(base,'Initialize main before publishing.')
        check(not previous or branch in refs,'Remote branch removed. Review required.')
        g('fetch','--no-tags','--depth=1',remote,branch if branch in refs else 'refs/heads/main')
        check(g('rev-parse','FETCH_HEAD')==base,'Remote changed during fetch.')
        g('read-tree',base)
        old=g('ls-tree','-r','--name-only',base,'--',prefix.rstrip('/'))
        if old:
            check(all(p.startswith(prefix) for p in old.splitlines()))
            g('update-index','--index-info',data=''.join('0 '+'0'*40+'\t'+p+'\n' for p in old.splitlines()).encode())
        # Hash only the selected files. No local project objects or history are transferred.
        with tempfile.TemporaryDirectory() as work:
            paths=[]
            for i,(path,value) in enumerate(sorted(files.items())):
                item=Path(work)/str(i)
                item.write_bytes(value)
                paths.append(str(item))
            if paths:
                hashes=g('hash-object','-w','--stdin-paths',data=('\n'.join(paths)+'\n').encode()).splitlines()
                check(len(hashes)==len(paths))
                g('update-index','--index-info',data=''.join('100644 '+h+'\t'+prefix+p+'\n'
                  for h,p in zip(hashes,sorted(files))).encode())
        tree=g('write-tree')
        if tree==g('rev-parse',base+'^{tree}') and branch in refs:
            return base
        check((branch not in refs and not old) or (previous and refs.get(branch)==previous),
              'Unexpected remote content. Review required.')
        commit=g('commit-tree',tree,'-p',base,'-m','Update Teamingneers project artifacts')
        g('push','--porcelain',remote,commit+':'+branch)
        check(g('ls-remote',remote,branch).split()[0]==commit,'Remote verification failed.')
        return commit

def tick(vault, cfg, state, transport=send):
    uid=cfg['project']
    check(V['ID'].fullmatch(uid))
    ref='refs/heads/projects/'+uid
    head=vault.published(ref)
    check(head,'Unknown local project.')
    if head==state.get('head') and cfg==state.get('config') and not state.get('failures'):
        return state
    saved=vault.verify(head)
    check(saved['project']['id']==uid)
    files=select(saved)
    digest=hashlib.sha256(json.dumps({p:hashlib.sha256(b).hexdigest() for p,b in files.items()},
                                     sort_keys=True).encode()).hexdigest()
    previous=state.get('remote')
    if cfg['publish'] and (files or previous) and (not previous or digest!=state.get('sent')):
        check(vault.published(ref)==head,'Revision changed during scan.')
        previous=transport(files,uid,previous)
        state['sent']=digest
    return dict(config=cfg, head=head, count=len(files), digest=digest, remote=previous,
                sent=state.get('sent'), status='Published' if cfg['publish'] and previous else 'Local observation',
                failures=0)

def watch():
    with (STORE/'lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        cfg=json.loads((STORE/'config.json').read_text())
        status=STORE/(cfg['project']+'.json')
        state=json.loads(status.read_text()) if status.exists() else {}
        vault=V['Vault'](SECRET)
        while state.get('failures',0)<4:
            try:
                updated=tick(vault,cfg,state)
                if updated!=state:
                    write(status,updated)
                state=updated
            except Exception as err:
                state['failures']=state.get('failures',0)+1
                state['status']=str(err) if type(err)==ValueError and str(err).startswith(('GitHub ','Git operation failed','Unexpected remote','Remote branch','Potential credential')) else 'Inspect local project and Git transport.'
                write(status,state)
            time.sleep(30)

def main(args):
    if args==['sign-in']:
        with tempfile.TemporaryDirectory() as td:
            git(td,'init','--bare','--template=','.')
            cfg=json.loads((STORE/'config.json').read_text())
            uid=cfg['project']
            check(V['ID'].fullmatch(uid),'Invalid project ID.')
            branch='refs/heads/teamingneers/'+uid
            target=branch if git(td,'ls-remote',REMOTE,branch) else 'refs/heads/main'
            git(td,'fetch','--no-tags','--depth=1',REMOTE,target)
            print('AI-ADAS sign-in. If prompted, enter karanala and paste only the token at the hidden Git password prompt.',flush=True)
            probe=('push','--dry-run',REMOTE,'FETCH_HEAD:'+branch)
            git(td,*probe,interactive=True)
            git(td,*probe)
            print('GitHub accepted a second check without prompts. No branch was changed.')
        return
    if args==['--watch']:
        return watch()
    if args==['status']:
        for f in STORE.glob('*.json'):
            print(f.read_text())
        return
    check(args==['stop'] or (len(args)==2 and args[0] in ('observe','publish')
          and V['ID'].fullmatch(args[1])),'Use observe or publish with project UUID, or status or stop.')
    if PLIST.exists():
        check(plistlib.loads(PLIST.read_bytes())['ProgramArguments'][4]==str(ROOT/'tools/artifact_agent.py'))
        subprocess.run(['/bin/launchctl','bootout',JOB],capture_output=True)
        PLIST.unlink()
    if args==['stop']:
        return
    uid=args[1]
    STORE.mkdir(mode=0o700,exist_ok=True)
    check(V['Vault'](SECRET).published('refs/heads/projects/'+uid))
    write(STORE/'config.json',dict(project=uid,publish=args[0]!='observe'))
    status=STORE/(uid+'.json')
    if status.exists():
        state=json.loads(status.read_text())
        state.update(failures=0,head=None,status='Starting')
        write(status,state)
    check(MAC['HELPER'].is_file())
    job=dict(Label=LABEL,ProgramArguments=[str(MAC['HELPER']),__import__('os').environ.get('TN_PYTHON', __import__('sys').executable),'-I','-B',
             str(ROOT/'tools/artifact_agent.py'),'--watch'],RunAtLoad=True)
    PLIST.write_bytes(plistlib.dumps(job))
    subprocess.run(['/bin/launchctl','bootstrap',MAC['DOMAIN'],str(PLIST)],check=True)

if __name__=='__main__':
    try:
        main(sys.argv[1:])
    except subprocess.TimeoutExpired:
        sys.exit('Git timed out. Have the token ready before opening Connect-ADAS.command.')
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc) if type(exc)==ValueError else 'Check the local project configuration, login helper and Git installation.')
