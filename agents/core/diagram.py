"""Shared isolated diagram rendering, repair and text fallback."""
from .base_agent import DiagramError, DraftAgent, check

class DiagramAgent(DraftAgent):
    tools=('infer','render','checkpoint')

    def generate(self,payload,data,infer,render,checkpoint):
        state=data['state']
        text_only=data.get('text_only',False)
        check(1<=self.config['repair_limit']<=4,'Invalid repair limit.')
        check(data['stage'] in self.config['stages'],'Unexpected diagram level.')
        target=payload['target']
        audit=state.get('diagramAudit') or {}
        if audit.get('id')!=target['id']:
            audit=dict(id=target['id'],skill=self.skill['renderer'],errors=[])
        previous=''
        while not text_only and len(audit['errors'])<=self.config['repair_limit']:
            n=len(audit['errors'])
            req=dict(payload)
            if n:
                req.update(variant=payload['variant']+n,diagramRepair=dict(number=n,diagnostic=audit['errors'][-1],previous=previous))
            try:
                draft=infer(req)
                previous=draft['text'][:2400]
                render(draft['text'])
                state.pop('diagramAudit',None)
                return dict(draft,diagramAudit=dict(audit,outcome='rendered'))
            except DiagramError as exc:
                audit['errors'].append(str(exc)[-350:])
                state['diagramAudit']=audit
                checkpoint()
        out=infer(dict(payload,designFormat='text',instruction='Write a plain text '+target['title']+
             ' for this requirement. Describe responsibilities, interfaces, constraints and interactions from approved inputs. Do not produce a diagram. '+data.get('guidance','')))
        check(out.get('designFormat')=='text','Text design unavailable.')
        state.pop('diagramAudit',None)
        if not text_only:
            out['diagramAudit']=dict(audit,outcome='text fallback')
        return out
