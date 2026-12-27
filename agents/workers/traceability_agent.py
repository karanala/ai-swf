"""Project parent identifiers and relations onto a draft branch."""
from ..core.base_agent import BaseAgent, check

class TraceabilityAgent(BaseAgent):
    name='traceability'

    def execute(self,data):
        links=[]
        for src in data['sources']:
            check(all(src.get(k) for k in self.skill['copy']),'Missing parent or relation.')
            link={k:src[k] for k in self.skill['copy']}
            check(not self.config['unique'] or link not in links,'Duplicate trace link.')
            links.append(link)
        return dict(links=links)
