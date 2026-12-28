"""Review a local candidate without mutating or advancing the register."""
import json
from .base_agent import ROOT,check
from .oem import digest,fields
from .records import now
from .web import check_receipt,review_basis
from ..workers.decomposition_agent import DecompositionAgent

def candidate(saved,base=ROOT.parent/'.tn-git/web',level='SYS.2'):
    check(level in ('SYS.2','SYS.3'),'Unsupported review stage.')
    from .project_profile import key
    name=key(saved['project'])
    import re
    check(re.fullmatch('[A-Za-z0-9_-]+',name),'Invalid project name.')
    pipeline=saved['pipeline']
    approval=next((r for r in pipeline['history'] if r['id']==pipeline['approved'].get('0')),None)
    check(approval and approval['cmd']=='approve','Stakeholder approval required.')
    from .policy_engine import policy_for
    policy=policy_for(saved['project']['id'])
    metadata=policy.get_metadata() if policy else None
    matches=[]
    for path in (base/name).glob('*/source.json'):
        check(not path.is_symlink() and not path.parent.is_symlink(),'Linked files blocked.')
        source=json.loads(path.read_text())
        if source['project']!=name or source['approval']!=approval:continue
        if source['profile'].get('engineering_policy')!=metadata:
            historical = (policy and policy.policy['policy_id']=='uber-web-typescript'
                          and source['profile'].get('engineering_policy') is None
                          and (path.parent/(level+'.review.json')).is_file())
            if not historical:continue
        basis=digest([approval,source['profile'],source['pin']])
        if path.parent.name==basis[:16] and (path.parent/'SYS.2.json').is_file():
            matches.append((path.parent,source,basis))
    check(len(matches)==1,'No unique web revision for the current approved source.')
    folder,source,basis=matches[0]
    def read(file):
        path=folder/file
        check(not path.is_symlink(),'Linked files blocked.')
        return json.loads(path.read_text())
    parents=[dict(id=r['id'],statement=r['text'],level='SYS.1',refs=r['refs']) for r in approval['register']]
    graph=DecompositionAgent().web_layer(parents,read('SYS.2.json'),'SYS.2',source['profile'])
    before={}
    if (folder/'SYS.2.revisions.json').exists():
        changes=read('SYS.2.revisions.json')
        check(changes['basis']==basis,'Wrong change history.')
        before=changes['before']
    receipt=folder/'SYS.2.review.json'
    if receipt.exists():
        check_receipt(read(receipt.name),basis,graph)
    views=[]
    if level=='SYS.3':
        check(receipt.exists(),'SYS.2 approval required.')
        basis=digest(read(receipt.name))
        parents=graph['nodes']
        before={}
        check(read('SYS.3.source.json')['basis']==basis,'Architecture needs the original SYS.2 approval.')
        graph=DecompositionAgent().web_layer(parents,read('SYS.3.json'),level,source['profile'])
        from .architecture import diagrams
        views=diagrams(folder,graph)
        receipt=folder/'SYS.3.review.json'
        if receipt.exists():
            check_receipt(read(receipt.name),basis,graph)
    return receipt,dict(views=views,hasArchitecture=level=='SYS.2' and receipt.exists() and (folder/'SYS.3.json').is_file(),name=saved['project']['name'],id=saved['project']['id'],parents=parents,graph=graph,before=before,
                        approved=receipt.exists(),basis=review_basis(basis,graph))

def decide(saved,req,base=ROOT.parent/'.tn-git/web'):
    level=req.get('level','SYS.2')
    path,data=candidate(saved,base,level)
    check(req.get('human') is True and req.get('confirm')=='APPROVE '+level and req.get('id')==data['id'],
          'Explicit human confirmation required.')
    check(not data['approved'] and not data['graph']['issues'] and req.get('basis')==data['basis'],
          'Review the latest revision before approval.')
    fields(req,['engineer','reason'])
    decision=dict(engineer=req['engineer'].strip(),reason=req['reason'].strip(),at=now(),
                  decision='approved',basis=data['basis'])
    with path.open('x') as out:
        json.dump(decision,out,indent=2)
    return dict(approved=True)

def page(saved,session,level='SYS.2'):
    _,data=candidate(saved,level=level)
    data['session']=session
    template=(ROOT/'core/web_review.html').read_text()
    return template.replace("default-src 'none';","default-src 'none'; connect-src 'self';").replace(
        '__WEB_DATA__',json.dumps(data).replace('<',r'\u003c')).encode()
