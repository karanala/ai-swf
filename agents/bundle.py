"""Embed the editable UI modules for the single-file local workspace."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
PAGE = ROOT.parent / 'prototype/index.html'
BEGIN = '// BEGIN generated prototype/ui'
END = '// END generated prototype/ui'

def build(page):
    if page.count(BEGIN)!=1 or page.count(END)!=1:
        raise ValueError('Expected one UI bundle in prototype/index.html')
    head, rest = page.split(BEGIN)
    _, tail = rest.split(END)
    blocks = []
    for path in sorted((PAGE.parent/'ui').glob('*.js')):
        code = path.read_text(encoding='utf-8')
        if '</script' in code.lower() or BEGIN in code or END in code:
            raise ValueError('Invalid inline UI module '+path.name)
        blocks.append('// prototype/ui/'+path.name+'\n'+code.rstrip()+'\n')
    if not blocks:
        raise ValueError('No UI modules found')
    return head + BEGIN + '\n' + '\n'.join(blocks) + END + tail

if __name__=='__main__':
    actual = PAGE.read_text(encoding='utf-8')
    expected = build(actual)
    if sys.argv[1:]==['--check']:
        if actual!=expected:
            sys.exit('Rebuild UI modules with python3 -I -B agents/bundle.py')
    elif not sys.argv[1:]:
        if actual!=expected:
            PAGE.write_text(expected,encoding='utf-8')
    else:
        sys.exit('Use --check or no arguments')
