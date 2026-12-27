"""Bind the assistant to the visible context and require citations."""
from ..core.base_agent import BaseAgent, check

class ChatAgent(BaseAgent):
    name='chat'

    def execute(self,data):
        check(self.config['model_role']=='reviewer','Invalid chat routing.')
        return dict(system=data['context']+self.skill['instruction'])
