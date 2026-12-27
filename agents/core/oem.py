"""Project-specific gates for one approved engineering layer at a time."""
import re
from .base_agent import check

def present(value):
    return isinstance(value,str) and value.strip().lower() not in ('','unknown','tbd','to be confirmed','n/a','none')

def fields(row,names):
    check(isinstance(row,dict) and all(present(row.get(k)) for k in names),'Required fields: '+', '.join(names))

def validate_layer(agent, parents, rows, level):
    policy=agent.config['oem']
    order=policy['levels']
    check(level in order and isinstance(rows,list) and rows,'Empty or unknown layer.')
    depth=order.index(level)
    index={p['id']:p for p in parents}
    check(len(index)==len(parents) and bool(depth)==bool(index),'Invalid upstream layer.')
    if depth:
        check(all(p['level']==order[depth-1] for p in parents),'Skipped layer.')
    seen=set()
    covered=set()
    links=[]
    tests=[]
    for row in rows:
        check(isinstance(row,dict) and not set(row)&{'approval','approved','release','signoff','review','evidence','verdict'},'Reserved decision field.')
        fields(row,agent.contract['oem']['fields'])
        rid=row['id']
        check(row['level']==level and re.fullmatch(r'[A-Za-z][A-Za-z0-9_.-]{0,79}',rid)
              and rid not in seen|set(index),'Invalid or repeated ID '+rid)
        seen.add(rid)
        ids=row.get('parent_ids')
        check(isinstance(ids,list) and all(isinstance(k,str) for k in ids) and len(set(ids))==len(ids)
              and bool(ids)==bool(depth) and set(ids)<=set(index),'Orphan or duplicate parent at '+rid)
        if row.get('domain')=='hardware':
            check(level=='SWE.1','Hardware routing only at domain requirements.')
        if depth and len(ids)==1 and row['asil']!=index[ids[0]]['asil']:
            siblings=[r for r in rows if isinstance(r,dict) and r.get('parent_ids')==ids]
            if len(siblings)==2 and all(isinstance(r.get('asil'),str) for r in siblings):
                safety_candidate(index[ids[0]]['asil'],[r['asil'] for r in siblings],row.get('ffi',{}))
        check(row['asil'] in policy['asil'],'Unrecognized safety classification.')
        for key in ids:
            p=index[key]
            check(row['cal']==p['cal'],'Cyber classification change requires independent review.')
            check(row['asil']==p['asil'],'Safety allocation change held for independent evidence review.')
            for relation in ('derives_from','satisfies'):
                links.append([rid,relation,key])
            if level in ('SYS.3','SWE.2','SWE.3'):
                links.append([key,'allocated_to',rid])
        covered.update(ids)
        statement=row['statement']
        if level in ('SYS.2','SWE.1'):
            check(len(re.findall(r'\bshall\b',statement,re.I))==1 and
                  re.fullmatch(r'(?:(?:While|When|If|Where) [^.!?;]+, )?[Tt]he [^.!?;]+ shall .+',statement)
                  and not re.search(r'[.!?;]\s+\D|\b(fast|appropriate|robust|etc|quickly|sufficient|soon)\b',statement,re.I),
                  'Use one unambiguous EARS requirement for '+rid)
            check(re.search(r'\b\d+(?:\.\d+)?\s*(?:ms|s|Hz|%|m|V|A|bytes|cycles|km/h|us|mm|°C)\b|\d+%',statement),
                  'Missing measurable bound. Consult the parent, never invent a threshold.')
            source=' '.join(index[k]['statement']+' '+index[k]['acceptance_criteria'] for k in ids)
            bounds=r'(?<![\w.])\d+(?:\.\d+)?\s*(?:ms|s|Hz|%|km/h|m|V|A|bytes|cycles|us|mm|°C)(?!\w)'
            normalized=lambda text:{re.sub(r'\s','',x) for x in re.findall(bounds,text)}
            check(normalized(statement) and normalized(statement)<=normalized(source),'Unsupported numeric bound.')
            check(not re.search(r'\b(class|uint\d+_t|std::|malloc|mutex|thread|struct)\b',statement),'Keep implementation decisions in design.')
        if level=='SWE.1':
            check(row.get('domain') in ('software','hardware'),'Domain required.')
        if level in ('SYS.3','SWE.2'):
            fields(row,['component'])
            ports=row.get('interfaces')
            check(isinstance(ports,list) and ports,'Missing interface contract.')
            for port in ports:
                fields(port,agent.contract['oem']['interface'])
        if level=='SWE.3':
            fields(row,['component','unit','algorithm','fault_reaction','header','test_skeleton'])
            check(all(index[k]['component']==row['component'] for k in ids),'Unallocated component.')
        tests.append(dict(id='TEST-'+rid,level=policy['verification'][level],expected=row['acceptance_criteria'],status='planned'))
        links.append(['TEST-'+rid,'verifies',rid])
    check(covered==set(index),'Uncovered upstream IDs: '+str(sorted(set(index)-covered)))
    check(not {t['id'] for t in tests}&(seen|set(index)),'Test ID collision.')
    return dict(nodes=rows,tests=tests,links=links)

def safety_candidate(parent,children,evidence):
    """Screen proposed splits. No evidence file or text can grant independence."""
    pairs={'D':[('A(D)','C(D)'),('B(D)','B(D)')],'C':[('A(C)','B(C)')],'B':[('A(B)','A(B)')]}
    check(tuple(sorted(children)) in pairs.get(parent,[]),'Unsupported project safety split.')
    fields(evidence,['spatial','temporal','communication','common_cause'])
    raise ValueError('Independent safety manager and component owner assessment required. Split blocked.')

def digest(obj):
    import hashlib,json
    return hashlib.sha256(json.dumps(obj,sort_keys=True,allow_nan=False).encode()).hexdigest()

def review_chain(agent,chain):
    """Validate every earlier layer, including its links and review binding."""
    check(isinstance(chain,list) and len(chain)<=6,'Invalid chain.')
    previous=[]
    used=set()
    basis=''
    for level,record in zip(agent.config['oem']['levels'],chain):
        graph=agent.validate_layer(previous,record['graph']['nodes'],level)
        check(graph==record['graph'],'Changed links or verification plan.')
        ids={r['id'] for r in graph['nodes']+graph['tests']}
        check(not used.intersection(ids),'Reused ID across levels.')
        used.update(ids)
        receipt=record['review']
        fields(receipt,['engineer','reason','at'])
        check(receipt['basis']==digest([basis,graph]),'Stale review. Reassess this layer and its descendants.')
        basis=digest(record)
        previous=[r for r in graph['nodes'] if r.get('domain')!='hardware']
    return previous,basis

def project_folder(name):
    from .base_agent import ROOT
    check(isinstance(name,str) and re.fullmatch('[A-Za-z0-9_-]{1,64}',name),'Invalid workspace name.')
    root=ROOT.parent/'.tn-git'/'oem'
    folder=root/name
    check(not root.is_symlink() and not folder.is_symlink() and folder.is_dir(),'Create the local OEM workspace first.')
    return folder

def approved_parent(agent,name,key):
    import json
    folder=project_folder(name)
    chain=[]
    for level in agent.config['oem']['levels']:
        path=folder/(level+'.review.json')
        if not path.exists():
            break
        check(not path.is_symlink(),'Linked approval file blocked.')
        record=json.loads(path.read_text())
        source=folder/(level+'.json')
        check(not source.is_symlink() and json.loads(source.read_text())==record['graph']['nodes'],'Stale upstream layer.')
        chain.append(record)
    parents,_=review_chain(agent,chain)
    matches=[p for p in parents if p['id']==key]
    check(len(matches)==1,'Select a reviewed parent from the current layer.')
    return matches[0]
