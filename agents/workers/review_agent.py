"""Build reviewer instructions without edit or approval privileges."""
from ..core.base_agent import BaseAgent, check

class ReviewAgent(BaseAgent):
    name='review'

    def execute(self,data):
        check(self.config['model_role']=='reviewer','Reviewer model required.')
        return dict(system=data['criteria']+' Task: '+self.skill['instruction'])
