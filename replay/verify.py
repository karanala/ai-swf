"""Verify a trusted source snapshot and exercise offline fixtures without cloud access."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import runpy
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
LOCK = 'replay/manifest.json'
CHECKS = [
    ('node', 'prototype/check-projects.cjs'),
    ('python', '-B', 'prototype/check-intake.py'),
    ('node', 'replay/workflow.cjs'),
    ('node', 'docs/06-check.cjs'),
    ('node', 'backlog/prepare.cjs', 'check'),
]

def verified():
    source = {LOCK: (ROOT / LOCK).read_bytes()}
    manifest = json.loads(source[LOCK])
    if manifest['schema'] != 1:
        raise SystemExit('Unknown manifest version')
    for name, expected in manifest['files'].items():
        path = ROOT / name
        if ROOT not in path.resolve().parents or path.is_symlink():
            raise SystemExit('Unexpected path ' + name)
        raw = path.read_bytes()
        if expected != {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}:
            raise SystemExit('Source mismatch before replay: ' + name)
        source[name] = raw
    print('Fact — Verified',len(source)-1,'source files.',flush=True)
    return source

def archive(target, source):
    checksum = Path(str(target)+'.sha256')
    if checksum.exists():
        raise SystemExit('Choose a new checksum destination.')
    with zipfile.ZipFile(target,'x') as bundle:
        for name in sorted(source):
            entry=zipfile.ZipInfo(name,(1980,1,1,0,0,0))
            entry.create_system=3
            entry.external_attr=(0o100755 if name=='prototype/Start.command' else 0o100644)<<16
            bundle.writestr(entry,source[name])
    with checksum.open('x') as out:
        out.write(hashlib.sha256(target.read_bytes()).hexdigest()+'  '+target.name+'\n')
    print('Fact — Created',target,checksum)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle',type=Path)
    args=parser.parse_args()
    source=verified()
    engine=runpy.run_path(str(ROOT/'replay/features.py'))
    current=engine['inventory'](ROOT)
    if current!={k:v for k,v in source.items() if k!=LOCK}:
        raise SystemExit('Unrecorded source change. Run the feature workflow.')
    rows=engine['records'](current)
    engine['validate'](current,rows)
    manifest=json.loads(source[LOCK])
    if manifest['features']!=[r['id'] for r in rows] or manifest['snapshot']!='teamingneers-replay-v'+str(len(rows)+1):
        raise SystemExit('Feature list differs from manifest')
    for name in sorted({name for row in rows for name in row['tests']}):
        CHECKS.append(('python','-I','-B',name) if name.endswith('.py') else ('node',name))
    for tool in ['git','node']:
        if not shutil.which(tool):
            raise SystemExit('Missing '+tool)
        subprocess.run([tool,'--version'],check=True)
    print('Python',sys.version.split()[0],flush=True)
    for tool,*flags in CHECKS:
        subprocess.run([sys.executable if tool=='python' else tool,*flags],cwd=ROOT,check=True)
    print('Fact — All',len(CHECKS),'offline checks passed. No cloud or product approval.')
    if args.bundle:
        if current!=engine['inventory'](ROOT) or source!=verified():
            raise SystemExit('Source changed during verification.')
        archive(args.bundle,source)
