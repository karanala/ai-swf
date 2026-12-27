"""Local engineering workbench. Never writes to the project vault."""
import argparse
import http.client
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agents.core.base_agent import check
from agents.core.oem import digest,review_chain
from agents.core.records import now
from agents.workers.decomposition_agent import DecompositionAgent

agent=DecompositionAgent()
levels=agent.config['oem']['levels']

def write(path,value):
    with path.open('x',encoding='utf8') as stream:
        json.dump(value,stream,indent=2,ensure_ascii=False)
        stream.write('\n')

def request(project,key):
    conn=http.client.HTTPConnection('127.0.0.1',19552,timeout=320)
    conn.request('POST','/assistant',json.dumps(dict(mode='oem',kind='requirements',project=project,parent_id=key)),
                 {'Origin':'http://127.0.0.1:19552','Content-Type':'application/json'})
    response=conn.getresponse()
    data=json.load(response)
    check(response.status==200,data.get('error','Local generation failed.'))
    return data['nodes']

def run(folder,action):
    chain=[]
    for level in levels:
        path=folder/(level+'.review.json')
        if not path.exists():
            break
        chain.append(json.loads(path.read_text()))
    parents,basis=review_chain(agent,chain)
    for record in chain:
        path=folder/(record['graph']['nodes'][0]['level']+'.json')
        check(json.loads(path.read_text())==record['graph']['nodes'],'Reviewed source changed. Start a new revision.')
    if len(chain)==len(levels):
        print('Unit design reviewed. Code generation requires separate engineering review.')
        return
    level=levels[len(chain)]
    path=folder/(level+'.json')
    check(not chain or parents,'Hardware work requires a separate engineering path.')
    if action=='generate':
        check(chain and not path.exists(),'Provide SYS.1.json first or inspect the existing draft.')
        rows=[]
        for parent in parents:
            cache=folder/(level+'-'+digest([basis,parent])+'.draft.json')
            if not cache.exists():
                write(cache,request(folder.name,parent['id']))
            rows.extend(json.loads(cache.read_text()))
        write(path,rows)
    graph=agent.validate_layer(parents,json.loads(path.read_text()),level)
    receipt=dict(engineer='preview',reason='preview',at=now(),basis=digest([basis,graph]))
    record=dict(graph=graph,review=receipt)
    review_chain(agent,chain+[record])
    print(level,len(graph['nodes']),'nodes',len(graph['links']),'links',path)
    if action=='review':
        check(sys.stdin.isatty(),'Interactive human review required.')
        print(json.dumps(graph,ensure_ascii=False,indent=2))
        receipt.update(engineer=input('Engineer name: '),reason=input('Review rationale: '))
        check(input('Type APPROVE '+level+' to accept this draft layer: ')=='APPROVE '+level,'No approval recorded.')
        review_chain(agent,chain+[record])
        check(json.loads(path.read_text())==graph['nodes'],'Draft changed during review.')
        write(folder/(level+'.review.json'),record)

if __name__=='__main__':
    from agents.core.oem import project_folder
    parser=argparse.ArgumentParser()
    parser.add_argument('project')
    parser.add_argument('action',choices=['check','generate','review'])
    args=parser.parse_args()
    try:
        run(project_folder(args.project),args.action)
    except (ValueError,OSError,KeyError,TypeError) as exc:
        sys.exit('Held — '+str(exc))
