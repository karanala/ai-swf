"""Interface and detailed design."""
from ..core.diagram import DiagramAgent
from ..core.base_agent import check

class DesignAgent(DiagramAgent):
    name='design'

    def generate(self,payload,data,infer,render,checkpoint):
        check(data['stage'] in [4, 5],'Incorrect diagram responsibility.')
        return super().generate(payload,data,infer,render,checkpoint)
