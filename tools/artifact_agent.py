"""Stable entry point for agents/artifact_agent.py."""
from pathlib import Path
import runpy

_source = Path(__file__).resolve().parents[1] / 'agents' / "artifact_agent.py"
if __name__ == '__main__':
    runpy.run_path(str(_source), run_name='__main__')
else:
    globals().update({k: v for k, v in runpy.run_path(str(_source)).items() if not k.startswith('__')})
