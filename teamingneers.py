"""Start the local software factory."""
from pathlib import Path
import runpy

if __name__=='__main__':
    runpy.run_path(str(Path(__file__).resolve().parent/'prototype/local.py'),run_name='__main__')
