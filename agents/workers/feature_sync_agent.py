"""Compute a local source delta. Packaging and publication stay with the watcher."""
from ..core.base_agent import BaseAgent, check

class FeatureSyncAgent(BaseAgent):
    name='feature_sync'

    def execute(self,data):
        old,new=data['previous'],data['current']
        check(self.config['include_removed'] is True,'Removal tracking required.')
        check(set(self.skill['compare'])=={'bytes','sha256'},'Unexpected inventory schema.')
        for item in (old,new):
            check(all(set(row)==set(self.skill['compare']) for row in item.values()),'Invalid inventory.')
        return dict(paths=sorted(k for k in set(old)|set(new) if old.get(k)!=new.get(k)))
