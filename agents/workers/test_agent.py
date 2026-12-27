"""Author verification specifications without creating execution evidence."""
from ..core.base_agent import DraftAgent, check

class TestAgent(DraftAgent):
    name='test'

    def generate(self,payload,data,infer):
        check(self.config['execution'] is False,'Execution is outside the test design role.')
        result=infer(payload)
        check(not set(result).intersection(self.skill['forbidden_results']),'Test design cannot report results.')
        return result
