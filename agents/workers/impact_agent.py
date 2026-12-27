"""Follow stored edges without authority to apply any revision."""
from ..core.base_agent import BaseAgent, check

class ImpactAgent(BaseAgent):
    name='impact'

    def instruction(self,hint,direction,reason):
        return hint+' '+direction+self.skill['instruction']+reason

    def execute(self,data):
        units,ids,i=data['units'],data['ids'],data['stage']
        check(units.get(i),'Missing selected artifact.')
        edges=[(ids[l['id']],j) for j,r in units.items() if r
               for l in r.get('links',r.get('sources',[])) if l['id'] in ids]
        def walk(start,reverse=False):
            found=set(start)
            while True:
                old=len(found)
                for a,b in edges:
                    if reverse:
                        a,b=b,a
                    if a in found:
                        found.add(b)
                if old==len(found):
                    return found
        up,down=walk([i],True),walk([i])
        related=walk(up) if self.config['manual_siblings'] else up|down
        rows=[]
        for j,r in units.items():
            if not r or j not in related:
                continue
            direction='Selected' if i==j else 'Upstream' if j in up else 'Downstream' if j in down else 'Consistency review'
            rid=data['labels'][j]
            rows.append(dict(i=j,id=rid,before=r['text'],direction=direction,manual=i==j or j not in up|down,tries=0))
        return dict(rows=rows)
