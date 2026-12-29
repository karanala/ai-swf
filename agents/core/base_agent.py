"""Local, versioned interfaces. Capabilities are injected by the caller."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
TYPES = {'object': dict, 'list': list, 'string': str, 'integer': int, 'bool': bool}

class DiagramError(ValueError):
    pass

class Repair(ValueError):
    pass

def check(ok, message='Invalid or stale checkpoint. Reopen the project.'):
    if not ok:
        raise ValueError(message)

def diagnostic(value):
    message = str(value)
    limit = 10000 if message.upper().startswith('HOLD') else 420
    return message if len(message) <= limit else message[:limit - 20] + '\n[Message shortened]'


def validate(fields, value, label):
    check(isinstance(value, dict), label+' must be an object.')
    for key, kind in fields.items():
        field=value.get(key)
        check(type(field) is TYPES[kind] and (kind!='string' or field.strip()),
              label+' requires '+key+' ('+kind+').')

class BaseAgent:
    name = ''
    tools = frozenset()

    def __init__(self):
        def read(folder):
            profile=json.loads((ROOT/folder/(self.name+'.json')).read_text(encoding='utf-8'))
            check(profile['agent']==self.name and profile['version']==1,'Incompatible '+folder+' profile.')
            return profile
        self.config=read('config')
        self.contract=read('contracts')
        self.skill=read('skills')
        check(set(self.config['tools'])==set(self.tools),'Unexpected permissions for '+self.name)
        check(self.config['local'] is True,'Only local workers are supported.')

    def invoke(self, data, **tools):
        check(set(tools)==set(self.tools) and all(callable(fn) for fn in tools.values()),
              'Invalid tools for '+self.name)
        validate(self.contract['input'],data,self.name+' input')
        result=self.execute(data,**tools)
        validate(self.contract['output'],result,self.name+' output')
        check(not set(result).intersection(('approved','approval','signoff','release','history','resume')),
              'Workers may not issue decisions.')
        return result

class DraftAgent(BaseAgent):
    tools=('infer',)

    def execute(self,data,**tools):
        stage=data['stage']
        check(stage in self.config['stages'],'Unexpected stage for '+self.name)
        payload=data['payload']
        validate(self.contract['request'],payload,self.name+' request')
        check(payload['kind']==self.config['kind'] and payload['mode']=='generate' and payload.get('workspace') is True,
              'Invalid drafting mode.')
        check(payload['target'].get('id') and payload['sources'],'Source and target required.')
        return self.generate(payload,data,**tools)

    def generate(self,payload,data,infer):
        return infer(payload)
