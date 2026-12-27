"""Versioned reusable web workflow. No project data or decisions in the preset."""
import hashlib,json
from .base_agent import ROOT,check

def profile():
    configs={p.stem:json.loads(p.read_text()) for p in sorted((ROOT/'config').glob('*.json'))}
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
            for part in ('skills','contracts','workers','core') for p in sorted((ROOT/part).rglob('*'))
            if p.suffix in ('.json','.py','.md')}
    return dict(name='Web Application',version=1,agents=configs,files=hashes,
                stages=['SYS.1','SYS.2','SYS.3'],humanApproval=True,
                decompositionModel='gemma4:12b',batchSize=10,maxAttempts=4,allocation='stakeholder',groupLimit=6)

def key(project):
    return project['id'] if project.get('factoryProfile') else project['name']

def allocation(parents,basis,limit):
    buckets={}
    for row in parents:
        buckets.setdefault(tuple(sorted(row['parent_ids'])),[]).append(row)
    groups=[]
    for origins,rows in buckets.items():
        check(origins,'Missing stakeholder links.')
        for start in range(0,len(rows),limit):
            batch=rows[start:start+limit]
            groups.append(dict(component='Capability '+' / '.join(origins),
                responsibility=batch[0]['statement'][:180],style='compact',
                parent_ids=[r['id'] for r in batch]))
    return dict(basis=basis,groups=groups)
