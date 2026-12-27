"""Local watcher lifecycle and read-only replay integrity checks."""
import contextlib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
LABEL = 'local.teamingneers.feature-sync'
PLIST = Path.home()/'Library'/'LaunchAgents'/(LABEL+'.plist')
LOG = Path.home()/'Library/Logs/Teamingneers-watcher.log'
SUPPORT = Path.home()/'Library/Application Support/Teamingneers'
APP = SUPPORT/'Teamingneers Sync.app'
DOMAIN = 'gui/'+str(os.getuid())
SERVICE = DOMAIN+'/'+LABEL
PACKAGE = re.compile(r'teamingneers-replay-v([1-9][0-9]*)\.zip')

def watcher_args(root):
    return [sys.executable,'-I','-B',str(root/'replay/features.py'),'--watch']

def tools_path():
    node=shutil.which('node') or '/Applications/ChatGPT.app/Contents/Resources/node'
    return str(Path(node).resolve().parent)+':/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin'

def configure():
    executable=APP/'Contents/MacOS/TeamingneersSync'
    info={'CFBundleIdentifier':LABEL,'CFBundleName':'Teamingneers Sync',
          'CFBundleExecutable':executable.name,'CFBundlePackageType':'APPL',
          'CFBundleVersion':'1','LSUIElement':True,
          'NSDocumentsFolderUsageDescription':'Read the Teamingneers checkout to check changes and build local replay packages.'}
    config={'Label':LABEL,'ProgramArguments':[str(executable),*watcher_args(ROOT)],'RunAtLoad':True,
            'KeepAlive':{'SuccessfulExit':False},'ThrottleInterval':30,
            'ProcessType':'Background','StandardErrorPath':str(LOG),
            'EnvironmentVariables':{'PATH':tools_path()}}
    PLIST.parent.mkdir(parents=True,exist_ok=True)
    if PLIST.exists():
        previous=plistlib.loads(PLIST.read_bytes())
        if previous['ProgramArguments'][-2:]!=watcher_args(ROOT)[-2:]:
            raise SystemExit('A different checkout is registered.')
    if not executable.is_file():
        with tempfile.TemporaryDirectory() as temp:
            swift=Path(temp)/'login.swift'
            shutil.copyfile(ROOT/'replay/login.swift.txt',swift)
            binary=Path(temp)/executable.name
            subprocess.run(['/usr/bin/swiftc',str(swift),'-o',str(binary)],check=True)
            executable.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(binary,executable)
            (APP/'Contents/Info.plist').write_bytes(plistlib.dumps(info))
            subprocess.run(['/usr/bin/codesign','--force','--sign','-',str(APP)],check=True)
    if PLIST.exists() and previous!=config:
        subprocess.run(['/bin/launchctl','bootout',SERVICE],stderr=subprocess.DEVNULL)
    PLIST.write_bytes(plistlib.dumps(config))
    if subprocess.run(['/bin/launchctl','print',SERVICE],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:
        subprocess.run(['/bin/launchctl','bootstrap',DOMAIN,str(PLIST)],check=True)
    else:
        subprocess.run(['/bin/launchctl','kickstart',SERVICE],check=True)
    print('Registered '+SERVICE)

@contextlib.contextmanager
def singleton(root):
    fd=os.open(root/'.tn-watcher.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    try:
        try:
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            yield False
        else:
            yield True
    finally:
        os.close(fd)

def running(root):
    with singleton(root) as available:
        return not available

def ensure(root):
    if running(root):
        return
    # Direct launcher also works before the login item has been registered.
    subprocess.Popen(watcher_args(root),env=dict(HOME=str(Path.home()),PATH=tools_path()),
                     start_new_session=True,stdin=subprocess.DEVNULL,
                     stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)

def heartbeat(root,state,detail=''):
    payload=dict(state=state,detail=detail,checked=time.time())
    with tempfile.NamedTemporaryFile(dir=root,prefix='.tn-',delete=False) as tmp:
        tmp.write(json.dumps(payload).encode())
    os.replace(tmp.name,root/'.tn-watcher.json')

def last_package(root):
    folder=root/'dist'
    if folder.is_symlink():
        return None,True
    bad=False
    candidates=[(int(m[1]),p) for p in folder.glob('*.zip') if (m:=PACKAGE.fullmatch(p.name))]
    for _,path in sorted(candidates,reverse=True):
        try:
            checksum=path.with_name(path.name+'.sha256')
            if path.is_symlink() or checksum.is_symlink() or not path.is_file() or not checksum.is_file():
                raise ValueError
            sha=hashlib.sha256(path.read_bytes()).hexdigest()
            if checksum.read_text().strip()!=sha+'  '+path.name:
                raise ValueError
            with zipfile.ZipFile(path) as z:
                lock=json.loads(z.read('replay/manifest.json'))
                if lock['snapshot']!=path.stem or sorted(z.namelist())!=sorted([*lock['files'],'replay/manifest.json']):
                    raise ValueError
                for key,meta in lock['files'].items():
                    if z.getinfo(key).file_size!=meta['bytes'] or hashlib.sha256(z.read(key)).hexdigest()!=meta['sha256']:
                        raise ValueError
            return dict(name=path.name,sha256=sha,created=path.stat().st_mtime),bad
        except (OSError,ValueError,KeyError,TypeError,RuntimeError,zipfile.BadZipFile):
            bad=True
    return None,bad

def status(root):
    package,bad=last_package(root)
    state='Stopped'
    detail=''
    checked=None
    if running(root):
        state='Starting'
        try:
            obj=json.loads((root/'.tn-watcher.json').read_bytes())
            checked=float(obj['checked'])
            state=obj['state']
            detail=obj['detail']
            if not 0<=time.time()-checked<30:
                state,detail='Stale','No recent watcher update'
        except (OSError,KeyError,TypeError,ValueError):
            pass
    warning=False
    if PLIST.is_file():
        try:
            warning=(SUPPORT/'login-state').read_text().strip()!='started'
        except OSError:
            warning=True
    return dict(state=state,detail=detail,checked=checked,package=package,invalid=bad,loginWarning=warning)

if __name__=='__main__':
    if sys.argv[1:]==['--install']:
        configure()
    else:
        print(json.dumps(status(ROOT),indent=2))
