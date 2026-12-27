"""Render a diagram in isolation with the same bundled presentation engine as the UI."""
from pathlib import Path
import base64
import functools
import re
import subprocess
import tempfile

CHROME='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

@functools.lru_cache(maxsize=1)
def engine():
    html=(Path(__file__).resolve().parents[1]/'prototype/index.html').read_text()
    return html.split('<script type="text/plain" id="engine">',1)[1].split('self.addEventListener(',1)[0]

def validate(text):
    source=base64.b64encode(text.encode()).decode()
    page="""<!doctype html><meta charset=utf-8><meta http-equiv="Content-Security-Policy"
    content="default-src 'none'; script-src 'unsafe-inline' 'wasm-unsafe-eval'; style-src 'unsafe-inline'; img-src data:">
    <body><script>""" + engine() + """
    const input=new TextDecoder().decode(Uint8Array.from(atob('"""+source+"""'),c=>c.charCodeAt(0)));
    const output=s=>document.body.textContent=s;
    self.runDiagram(input.split(/\\r?\\n/),svg=>output(svg.includes('<svg')?'OK':'Invalid SVG'),
      error=>output(String(error).slice(-300)),{maxSvgSize:4000});
    </script>"""
    with tempfile.TemporaryDirectory() as folder:
        file=Path(folder)/'diagram.html'
        file.write_text(page)
        try:
            result=subprocess.run([CHROME,'--headless','--user-data-dir='+folder+'/profile','--no-first-run',
                '--disable-sync','--disable-extensions','--disable-background-networking','--disable-component-update',
                '--disable-default-apps','--proxy-server=http://127.0.0.1:1','--host-resolver-rules=MAP * ~NOTFOUND',
                '--dump-dom',file.as_uri()],capture_output=True,text=True,timeout=20)
        except (OSError,subprocess.TimeoutExpired):
            raise ValueError('Local diagram renderer unavailable or timed out.')
        match=re.search(r'<body>([^<]{1,400})</body>',result.stdout)
        if result.returncode or not match:
            raise ValueError('Local diagram renderer unavailable.')
        if match[1]!='OK':
            raise ValueError(match[1])
