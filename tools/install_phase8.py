"""Restore a private environment from the local macOS arm64 kit, without an index."""
from pathlib import Path
import hashlib,json,subprocess,tempfile

root=Path(__file__).resolve().parents[1]
media=root/'.offline'
trusted=(root/'tools/phase8-lock.json').read_bytes()
if trusted!=(media/'approved.json').read_bytes():
    raise SystemExit('HOLD · Dependency inventory mismatch')
lock=json.loads(trusted)
runtime=media/'python'/('cpython-'+lock['python']+'-macos-aarch64-none')/'bin/python3.13'
requirements=[]
for pin in lock['wheels']:
    wheel=media/pin['file']
    if wheel.is_symlink() or wheel.parent!=media or hashlib.sha256(wheel.read_bytes()).hexdigest()!=pin['sha256']:
        raise SystemExit('HOLD · Check '+pin['name'])
    requirements.append('{name}=={version} --hash=sha256:{sha256}'.format(**pin))
env=root/'.venv'
if env.exists():
    raise SystemExit('HOLD · Existing environment retained. Run preflight or restore in a fresh directory.')
subprocess.run([runtime,'-I','-m','venv',env],check=True)
python=env/'bin/python'
with tempfile.NamedTemporaryFile(mode='w') as req:
    req.write('\n'.join(requirements)+'\n')
    req.flush()
    subprocess.run([python,'-I','-m','pip','--isolated','--disable-pip-version-check','install',
        '--no-index','--no-cache-dir','--only-binary=:all:','--find-links',media,'--require-hashes','-r',req.name],check=True)
subprocess.run([python,'-I','-B',root/'tools/preflight.py'],check=True)
