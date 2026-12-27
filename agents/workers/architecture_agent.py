"""System and software architecture."""
from ..core.diagram import DiagramAgent
from ..core.base_agent import check

class ArchitectureAgent(DiagramAgent):
    name='architecture'

    def generate(self,payload,data,infer,render,checkpoint):
        check(data['stage'] in [11, 3],'Incorrect diagram responsibility.')
        return super().generate(payload,data,infer,render,checkpoint)
