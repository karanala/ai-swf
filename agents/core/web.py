"""Web requirements are reviewed independently of legacy register approvals."""
import re
from .oem import check, digest, fields

def numbers(text):
    return set(re.findall(r'(?<![\w.])\d+(?:\.\d+)?(?:%|\s*(?:ms|seconds?|minutes?|hours?|km|days?)\b)?',text.lower()))

def web_graph(parents,children,level,levels):
    check(level in levels[1:] and parents and children,'Missing web layer.')
    previous=levels[levels.index(level)-1]
    ids={p['id']:p for p in parents}
    check(len(ids)==len(parents) and all(p['level']==previous for p in parents),'Invalid upstream layer.')
    seen=set(ids)
    up={}
    down={k:[] for k in ids}
    tests=[]
    issues=[]
    links=[]
    for row in children:
        fields(row,['id','statement','acceptance_criteria'])
        key=row['id']
        check(key not in seen and row['level']==level and re.fullmatch(r'[A-Za-z0-9_.-]+',key),'Invalid web ID or level.')
        check(not set(row)&{'approval','approved','signoff','release','verdict'},'Reserved decision field.')
        seen.add(key)
        refs=row['parent_ids']
        check(isinstance(refs,list) and refs and len(set(refs))==len(refs) and set(refs)<=set(ids),'Missing parent.')
        up[key]=refs
        for ref in refs:
            down[ref].append(key)
            links.append([key,'derives_from',ref])
        statement=row['statement']
        check_text=row['acceptance_criteria']
        def flag(reason):
            issues.append(dict(id=key,reason=reason))
        if level in ('SYS.2','SWE.1'):
            if len(re.findall(r'\bshall\b',statement,re.I))!=1:
                flag('Use one shall per requirement')
            if re.search(r'\b(fast|appropriate|robust|etc|quickly|soon|real.time|immediately|timely|seamless|promptly)\b',statement+' '+check_text,re.I):
                flag('Check ambiguous or unbounded wording')
            source=' '.join(ids[k]['statement'] for k in refs)
            if numbers(statement+' '+check_text)-numbers(source):
                flag('Check numeric values against source')
        if level in ('SYS.3','SWE.2'):
            fields(row,['component','interface','request','response','authorization','error_behavior'])
        if level=='SWE.3':
            fields(row,['component','unit','algorithm','test_skeleton','error_behavior'])
            check(all(ids[k]['component']==row['component'] for k in refs),'Wrong component.')
        test='TEST-'+key
        check(test not in seen,'Test ID collision.')
        seen.add(test)
        tests.append(dict(id=test,expected=check_text,status='planned'))
        links.append([test,'verifies',key])
        up[test]=[key]
        down[key]=[test]
    for ref in ids:
        check(down[ref],'Uncovered parent '+ref)
        text=' '.join(r['statement'] for r in children if ref in r['parent_ids'])
        if numbers(ids[ref]['statement'])-numbers(text):
            issues.append(dict(id=ref,reason='Check missing source numbers or units'))
    return dict(level=level,nodes=children,tests=tests,links=links,upstream=up,downstream=down,issues=issues)

def review_basis(source,graph):
    return digest(['web',source,graph])

def check_receipt(receipt,source,graph):
    fields(receipt,['engineer','reason','at'])
    check(not graph['issues'] and receipt['decision']=='approved' and
          receipt['basis']==review_basis(source,graph),'Missing or stale human approval.')
