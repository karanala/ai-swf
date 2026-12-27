"""Local verification only. The approved dependency media is supplied separately."""
import hashlib
import json
from pathlib import Path
import platform
import sqlite3
import subprocess
import sys
import zipfile
import importlib.metadata

BASE=Path(__file__).resolve().parents[1]
def readiness(root=BASE,profile='workspace'):
    issues=[]
    for key in ('prototype/index.html','prototype/local.py','prototype/vault.py',
                'agents/runtime.py','agents/recovery.py','agents/cpp17.py','agents/sync_runtime.py',
                'agents/features.py','agents/workflow.py','agents/stages.json','agents/render.py',
                'agents/skills/cpp17.json','agents/skills/plantuml-skill.md'):
        if not (root/key).is_file(): issues.append('Missing '+key)
    for module in ('base_agent','diagram','records','registry','scheduler','supervisor'):
        path=f'agents/core/{module}.py'
        if not (root/path).is_file(): issues.append('Missing '+path)
    for role in ('requirements','decomposition','architecture','design','coding','test',
                 'review','chat','impact','traceability','git','feature_sync'):
        for path in (f'agents/workers/{role}_agent.py',f'agents/config/{role}.json',
                     f'agents/contracts/{role}.json',f'agents/skills/{role}.json'):
            if not (root/path).is_file(): issues.append('Missing '+path)
    try:
        git=subprocess.check_output(['/usr/bin/git','--version'],timeout=5,text=True).strip()
    except (OSError,subprocess.SubprocessError):
        git='missing'
        issues.append('Git missing')
    if profile=='workspace':
        if sys.version_info[:2]!=(3,13): issues.append('CPython 3.13 required')
        try:
            media=root/'.offline'
            trusted=(root/'tools/phase8-lock.json').read_bytes()
            if (media/'approved.json').read_bytes()!=trusted:
                raise ValueError('Wheel lock mismatch')
            pins=json.loads(trusted)
            if platform.python_implementation()!='CPython' or platform.python_version()!=pins['python'] or platform.machine()!=pins['machine']:
                issues.append('Pinned Python build or architecture mismatch')
            assert_names={'fastapi','pydantic','uvicorn'}
            found=set()
            for pin in pins['wheels']:
                name=pin['name'].lower()
                found.add(name)
                wheel=media/pin['file']
                if not pin['origin'].startswith('https://files.pythonhosted.org/') or wheel.parent!=media or wheel.suffix!='.whl' or wheel.is_symlink() or hashlib.sha256(wheel.read_bytes()).hexdigest()!=pin['sha256']:
                    issues.append('Unverified wheel '+name)
                    continue
                installed=importlib.metadata.distribution(name)
                if installed.version!=pin['version']: issues.append('Version mismatch '+name)
                with zipfile.ZipFile(wheel) as package:
                    for member in package.namelist():
                        if member.endswith('/') or member.endswith('/RECORD'): continue
                        target=installed.locate_file(member)
                        if not target.is_file() or target.read_bytes()!=package.read(member):
                            issues.append('Installed file mismatch '+name)
                            break
            if not assert_names<=found or len(found)!=len(pins['wheels']): issues.append('Incomplete web pins')
            if not issues:
                subprocess.run([sys.executable,'-I','-m','pip','check'],check=True,capture_output=True,timeout=30)
        except (OSError,ValueError,KeyError,TypeError,importlib.metadata.PackageNotFoundError,subprocess.SubprocessError,zipfile.BadZipFile):
            issues.append('Approved offline wheel bundle or installed dependency missing')
    return dict(profile=profile,status='HOLD' if issues else 'READY',issues=issues,python=platform.python_version(),git=git,sqlite=sqlite3.sqlite_version)

if __name__=='__main__':
    result=readiness(profile='preview' if '--preview' in sys.argv else 'workspace')
    print(json.dumps(result,indent=2))
    sys.exit(int(bool(result['issues'])))
