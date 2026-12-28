import json, os, subprocess, time, urllib.request
from pathlib import Path
root=Path(__file__).resolve().parent
def status():
    with urllib.request.urlopen('http://127.0.0.1:19552/sync',timeout=5) as r:
        return json.load(r)
print('Waiting for generation to finish',flush=True)
while True:
    try:
        r=status()['recovery']
        if not r['ids'] and r['state']!='Checking saved work':
            break
    except OSError:
        pass
    time.sleep(15)
assert json.loads((root/'replay/manifest.json').read_text())['snapshot']=='teamingneers-replay-v37'
assert not status()['recovery']['ids']
subprocess.run(['launchctl','kickstart','-k','gui/'+str(os.getuid())+'/local.teamingneers.workspace'],check=True)
for _ in range(30):
    time.sleep(1)
    try:
        s=status()
        if s['package']['name']=='teamingneers-replay-v37.zip' and not s['invalid']:
            break
    except OSError:
        pass
else:
    raise SystemExit('Could not verify restarted v37')
uid='7102f2ba-31f7-47c2-ae9d-add565c1e7c5'
p=json.loads(subprocess.check_output(['/usr/bin/git','--git-dir='+str(root/'.tn-git/artifacts.git'),'show','refs/heads/projects/'+uid+':workspace.json']))['pipeline']
pending=p.get('pending') or {}
rows=((p.get('batch') or {}).get('rows') or [pending]) if pending.get('i')==6 else []
print('Restarted verified v37. Approved stages:',list(p['approved']))
print('Pending cited C11 proposal:',bool(rows) and all(r.get('language')=='c11' and r.get('model')=='qwen2.5-coder:14b' and r.get('approved_context',{}).get('project')==uid for r in rows))
