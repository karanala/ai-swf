"""Test-only JSON pipe to exercise Python with the existing synthetic model fixtures."""
import json
import runpy
from pathlib import Path

api=runpy.run_path(str(Path(__file__).resolve().parents[1]/'agents/workflow.py'))
def emit(obj):
    print(json.dumps(obj,ensure_ascii=True,separators=(',',':')),flush=True)

def run():
    init=json.loads(input())
    state=init['state']
    paused=False
    def query(key,value):
        nonlocal paused
        if key=='request' and value.get('target',{}).get('id')==init.get('observe'):
            emit({key:value,'checkpoint':work.snapshot()})
        else:
            emit({key:value})
        reply=json.loads(input())
        paused=reply.get('paused',False)
        if not reply['ok']:
            kind=api['DiagramError'] if reply.get('diagramError') else api['Repair'] if reply.get('repair') else ValueError
            raise kind(reply['error'])
        return reply['data']
    def request(body):
        return query('request',body)
    work=api['Workflow'](state,request,lambda text:query('render',text),lambda _:None,lambda:paused)
    try:
        if work.prepare(init['args']):
            work.run()
        emit(dict(saved=work.snapshot()))
    except ValueError as e:
        emit(dict(error=str(e)))

if __name__=='__main__':
    run()
