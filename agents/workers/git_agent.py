"""Select only approved artifact paths. This worker has no networking tools."""
import re
from ..core.base_agent import BaseAgent, check

SECRET = re.compile(r'(?i)-----BEGIN [^-\n]*PRIVATE KEY|(?:password|api[_-]?key|secret|access[_-]?token|authorization)\s*[:=]\s*\S+|bearer\s+\S+|gh[pousr]_[\w]{16,}|github_pat_\w+|sk-[\w-]{16,}|AKIA[A-Z0-9]{16}')

class GitAgent(BaseAgent):
    name='git'

    def execute(self,data):
        extensions='|'.join(map(re.escape,self.config['extensions']))
        pattern=self.skill['filename']+r'\.('+extensions+')'
        files={}
        for path,value in data['files'].items():
            stage,_,leaf=path.rpartition('/')
            if stage in data['stages'] and re.fullmatch(pattern,leaf):
                check(not SECRET.search(value) and not re.search(r'(?i)https?://[^\s/]+@',value),
                      'Potential credential. Inspect locally.')
                files[path]=value.encode()
        return dict(files=files)
