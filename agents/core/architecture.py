"""One local proposal per group of explicitly allocated system requirements."""
import json
import re
from .base_agent import ROOT,check
from .oem import digest,fields
from .records import now

def allocations(plan,basis,parents):
    check(plan['basis']==basis,'Review the architecture allocation against the current system approval.')
    index={r['id']:r for r in parents}
    covered=set()
    result=[]
    for group in plan['groups']:
        fields(group,['component','responsibility'])
        refs=group['parent_ids']
        check(isinstance(refs,list) and refs and len(refs)==len(set(refs)) and set(refs)<=set(index),'Invalid architecture parent.')
        covered.update(refs)
        result.append((group['component'],group['responsibility'],[index[k] for k in refs]))
    check(covered==set(index) and covered,'Unallocated system requirements.')
    return result

def grouped(folder,source,parents,basis,api,read,save):
    plan=read(folder/'SYS.3.plan.json')
    groups=allocations(plan,basis,parents)
    system=read(ROOT/'skills/web_architecture.json')['instruction']
    from .policy_engine import policy_for, policy_system
    policy=policy_for(dict(id=source.get('project_id',source['project']),codingPolicy=source.get('coding_policy')))
    if source['profile'].get('engineering_policy'):
        check(policy and policy.get_metadata()==source['profile']['engineering_policy'],'Architecture policy changed or project key is not an ID.')
    system=policy_system(system,policy,'architecture')
    keys=[k for k in read(ROOT/'contracts/web.json')['SYS.3'] if k!='component']
    schema=dict(type='object',required=keys,properties={k:dict(type='string') for k in keys},additionalProperties=False)
    out=[]
    cache=folder/'architecture-proposals'
    cache.mkdir(exist_ok=True)
    for i,(component,title,entries) in enumerate(groups,1):
        plan_group=plan['groups'][i-1]
        prompt=json.dumps(dict(component=component,responsibility=title,inputs=[[e['id'],e['statement'],e['acceptance_criteria']] for e in entries]),ensure_ascii=False)
        check(len(prompt)<10500,'Split the architecture group to fit the local context.')
        instruction=system
        if 'style' in plan_group:
            check(plan_group['style']=='compact','Unknown architecture format.')
            instruction+=' Write only one short plain English sentence per field, under 25 words. No JSON embedded in strings. Avoid repetition. Describe access control and failure handling even for internal calls.'
        path=cache/(digest([basis,instruction,prompt])+'.json')
        refs=[e['id'] for e in entries]
        if not path.exists():
            models=[x for x in api('tags')['models'] if x['name']==source['model']]
            check(len(models)==1 and all(x['digest']==source['pin'] and not x.get('remote_host') and not x.get('remote_model') for x in models+api('ps')['models']),'Pinned local model required.')
            tries=path.with_suffix('.attempts')
            for attempt in range(read(tries) if tries.exists() else 0,4):
                save(tries,attempt+1)
                guard=' Do not include sample credentials, headers, secrets, tokens or Bearer syntax. Refer to the authenticated session abstractly and use plain English only.'
                result=api('generate',dict(model=source['model'],system=instruction+guard,prompt=prompt,format=schema,
                    stream=False,think=False,options=dict(num_ctx=8192 if policy else 4096,num_predict=1250,temperature=0.2+attempt*0.12,repeat_penalty=1.15,seed=attempt)))
                try:
                    check(result.get('done_reason')=='stop','Incomplete architecture.')
                    row=json.loads(result['response'])
                    fields(row,keys)
                    check(set(row)==set(keys),'Unexpected architecture field.')
                    from ..workers.git_agent import SECRET
                    check(not SECRET.search(json.dumps(row,ensure_ascii=False)),'Possible sensitive value withheld.')
                except ValueError as exc:
                    print(title,attempt+1,str(exc)[:100],flush=True)
                    continue
                save(path,dict(proposal=row,source=basis,model=source['model'],pin=source['pin'],at=now(),inputs=refs))
                break
            else:
                raise ValueError('Four attempts reached. Engineer review required.')
        print('Contract',i,title,flush=True)
        record=read(path)
        check(record['inputs']==refs and record['pin']==source['pin'] and record['source']==basis,'Stale architecture proposal.')
        fields(record['proposal'],keys)
        check(set(record['proposal'])==set(keys),'Unexpected proposal fields.')
        out.append(dict(record['proposal'],id=f'ARCH-{i:03}',level='SYS.3',component=component,responsibility=title,parent_ids=refs))
    return out

def diagrams(folder,graph):
    """Load only diagram pairs matching the hashes on the reviewed contracts."""
    import base64,hashlib,re
    views=[]
    for node in graph['nodes']:
        for view in node.get('views',[]):
            fields(view,['name','title','puml','svg'])
            check(re.fullmatch('[a-z0-9_-]+',view['name']),'Invalid diagram name.')
            pair=dict(title=view['title'],contract=node['id'])
            for extension in ('puml','svg'):
                path=folder/'architecture-proposals'/(view['name']+'.'+extension)
                check(not path.is_symlink() and not path.parent.is_symlink(),'Linked diagram blocked.')
                raw=path.read_bytes()
                check(hashlib.sha256(raw).hexdigest()==view[extension],'Diagram changed. Review its revision.')
                pair[extension]=base64.b64encode(raw).decode() if extension=='svg' else raw.decode()
            views.append(pair)
    return views


def trace_plantuml(graph):
    """Generate a self-contained architecture trace view from validated graph IDs."""
    nodes=graph['nodes']
    parents=sorted({parent for node in nodes for parent in node['parent_ids']})
    parent_keys={identifier:f'R{index}' for index,identifier in enumerate(parents,1)}
    lines=['@startuml','left to right direction','skinparam shadowing false','package "Approved SYS.2 requirements" {']
    for identifier,key in parent_keys.items():
        check(re.fullmatch(r'[A-Za-z0-9_.-]+',identifier),'Invalid requirement ID.')
        lines.append(f'  rectangle "{identifier}" as {key}')
    lines.extend(['}','package "SYS.3 architecture" {'])
    for index,node in enumerate(nodes,1):
        check(re.fullmatch(r'[A-Za-z0-9_.-]+',node['id']),'Invalid architecture ID.')
        name=re.sub(r'[^A-Za-z0-9 ._()-]', ' ',node['component'])[:72].strip()
        lines.append(f'  component "{node["id"]}\\n{name}" as A{index}')
    lines.append('}')
    for index,node in enumerate(nodes,1):
        for parent in node['parent_ids']:
            lines.append(f'A{index} ..> {parent_keys[parent]} : derives from')
    return '\n'.join(lines+['@enduml'])+'\n'


def review_architecture(folder,parents,profile,basis,read):
    """Select a revision proposal while retaining the original SYS.3 receipt."""
    from .web import check_receipt,review_basis,web_graph
    graph=web_graph(parents,read('SYS.3.json'),'SYS.3',profile['levels'])
    name='SYS.3.review.json'
    if (folder/'SYS.3.revision.json').exists():
        revision=read('SYS.3.revision.json')
        check_receipt(read(name),basis,graph)
        check(revision['previous']==review_basis(basis,graph),'SYS.3 revision has a stale approved basis.')
        updated=web_graph(parents,revision['nodes'],'SYS.3',profile['levels'])
        check(updated['links']==graph['links'],'SYS.3 revision changed approved SYS.2 allocations.')
        graph=updated
        basis=digest([basis,revision['previous']])
        name='SYS.3.revision.review.json'
    return graph,basis,folder/name
