"""Decompose approved sources, preserving the bounded notes for each source."""
from ..core.base_agent import DraftAgent, check
from ..core.records import js, plan

class DecompositionAgent(DraftAgent):
    name='decomposition'

    def generate(self,payload,data,infer):
        check(all(s.get('id') and s.get('text') for s in payload['sources']),'Missing parent requirement.')
        return infer(payload)

    def fit(self,sources,target,ask):
        """Preserve authoritative inputs for virtual-context callers."""
        return sources,[]

    def fit_legacy(self,sources,target,ask):
        """Explicit compatibility path; notes are not lossless context."""
        if len(js(sources).encode())<=self.config['source_budget']:
            return sources,[]
        bounded,notes=[],[]
        for r in sources:
            if len(js(r).encode())<=2300:
                bounded.append(r)
                continue
            d=plan(r['text'],r['id'])
            start=0
            raw=r['text'].encode('utf-16-le')
            note=''
            for end in d['ends']:
                if end-start<2600 and end!=d['ends'][-1]:
                    continue
                out=ask(dict(workspace=True,mode='ask',kind='requirements',previous=note,
                    target=dict(id=r['id'],type=r.get('type','Source'),text=raw[start*2:end*2].decode('utf-16-le')),
                    instruction=self.skill['summary'].format(type=target['type'])))
                note=out['text']
                check(len(js(note).encode())<=self.config['note_budget'],'Source notes exceed budget.')
                notes.append(dict(source=r['id'],start=start,end=end,model=out['model'],text=note))
                start=end
            bounded.append(dict(r,text=note,type=r.get('type','Source')+' · condensed context'))
        check(len(js(bounded).encode())<=self.config['source_budget'],'Context cannot fit safely.')
        return bounded,notes

    def validate_layer(self,parents,rows,level):
        from ..core.oem import validate_layer
        return validate_layer(self,parents,rows,level)

    def propose_children(self,parent,generate):
        levels=self.config['oem']['levels']
        check(parent['level'] in levels[:-1],'Unit design is the final layer.')
        check(parent.get('domain')!='hardware','Route hardware to hardware engineering.')
        level=levels[levels.index(parent['level'])+1]
        prompt=js(dict(parent=parent,level=level,contract=self.contract['oem']))
        check(len(prompt.encode())<=self.config['source_budget'],'Split the upstream artifact for review.')
        response=generate(self.skill['oem'],prompt)
        check(isinstance(response,dict) and set(response)=={'nodes'},'Source incomplete. Engineer review required.')
        return self.validate_layer([parent],response['nodes'],level)

    def web_layer(self,parents,children,level,profile):
        from ..core.web import web_graph
        check(profile['profile']=='web' and profile['version']==1,'Unknown web policy.')
        return web_graph(parents,children,level,profile['levels'])
