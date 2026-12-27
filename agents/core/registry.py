"""Explicit, local registration. Profile content cannot import code."""
from .records import STAGES
from .base_agent import check
from ..workers.requirements_agent import RequirementsAgent
from ..workers.decomposition_agent import DecompositionAgent
from ..workers.architecture_agent import ArchitectureAgent
from ..workers.design_agent import DesignAgent
from ..workers.coding_agent import CodingAgent
from ..workers.test_agent import TestAgent
from ..workers.review_agent import ReviewAgent
from ..workers.chat_agent import ChatAgent
from ..workers.traceability_agent import TraceabilityAgent
from ..workers.impact_agent import ImpactAgent
from ..workers.git_agent import GitAgent
from ..workers.feature_sync_agent import FeatureSyncAgent

WORKERS={}
BY_STAGE={}
for cls in (RequirementsAgent,DecompositionAgent,ArchitectureAgent,DesignAgent,
            CodingAgent,TestAgent,ReviewAgent,ChatAgent,TraceabilityAgent,
            ImpactAgent,GitAgent,FeatureSyncAgent):
    check(cls.name not in WORKERS,'Duplicate worker.')
    worker=WORKERS[cls.name]=cls()
    for i in worker.config.get('stages',[]):
        check(i in STAGES and i not in BY_STAGE and STAGES[i]['kind']==worker.config['kind'],
              'Invalid or duplicate stage owner.')
        BY_STAGE[i]=worker
        STAGES[i]['hint']=worker.skill['instructions'][str(i)]
check(STAGES.keys()==BY_STAGE.keys(),'Missing stage owner.')

def format_for(kind,target):
    for i,stage in STAGES.items():
        if stage['kind']==kind and target.get('id','').split('-')[0]==stage['id'].split('-')[0]:
            return BY_STAGE[i].skill['format']
    name=dict(requirements='requirements',design='design',code='coding',tests='test')[kind]
    return WORKERS[name].skill['format']

def dispatch(i,payload,state,text_only,guidance,infer,render,checkpoint):
    agent=BY_STAGE[i]
    tools=dict(infer=infer,render=render,checkpoint=checkpoint)
    data=dict(stage=i,payload=payload)
    if 'render' in agent.tools:
        audit={k:state[k] for k in ('diagramAudit',) if k in state}
        def sync_audit():
            if 'diagramAudit' in audit:
                state['diagramAudit']=audit['diagramAudit']
            else:
                state.pop('diagramAudit',None)
        def save_progress():
            sync_audit()
            checkpoint()
        data.update(state=audit,text_only=text_only,guidance=guidance)
        result=agent.invoke(data,infer=infer,render=render,checkpoint=save_progress)
        sync_audit()
        return result
    return agent.invoke(data,**{k:tools[k] for k in agent.tools})
