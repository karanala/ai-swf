"""Local entry point for previously bookmarked workspaces."""
import runpy
from pathlib import Path
import uvicorn
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

app=FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
app.add_middleware(TrustedHostMiddleware,allowed_hosts=['127.0.0.1'])
readiness=runpy.run_path(str(Path(__file__).resolve().parents[1]/'tools/preflight.py'))['readiness']

@app.get('/')
def workspace():
    return RedirectResponse('http://127.0.0.1:19552/',headers={'Cache-Control':'no-store'})

@app.get('/ready')
def ready():
    return readiness()

if __name__=='__main__':
    uvicorn.run(app,host='127.0.0.1',port=19553,access_log=False,proxy_headers=False)
