"""Wire-format functions shared by legacy checkpoints and workers."""
import json
from datetime import datetime, timezone
from .base_agent import check, ROOT

STAGES={r['i']:r for r in json.loads((ROOT/'stages.json').read_text())}

def js(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':'),allow_nan=False)

def now():
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')

def segment(i):
    return f'S{i+1:04d}'

def itemkey(i,stake):
    return STAGES[i]['id'].split('-')[0]+stake[3:] if i else stake

def joined(rows,i):
    return '\n'.join(r['id']+(' ← '+r['from'] if i else '')+' · '+r['text'] for r in rows)

def norm(text):
    return ' '.join(text.split())

def register(d):
    merged={}
    for i,raw in enumerate(d['rows']):
        for text in d['edits'].get(str(i),raw):
            original=d.get('originalIds',{}).get(str(i))
            key=(norm(text),original) if 'originalIds' in d else norm(text)
            r=merged.setdefault(key,dict(id=f'STK-{len(merged)+1:04d}',text=text.strip(),refs=[]))
            if original:
                r['originalId']=original
            if i not in r['refs']:
                r['refs'].append(i)
    return list(merged.values())

def plan(text,root):
    # Stored source offsets use JavaScript UTF-16 code units, including surrogate pairs.
    ends,batches=[],[]
    start=boundary=size=offset=0
    for pos,ch in enumerate(text):
        offset+=2 if ord(ch)>65535 else 1
        size+=len(ch.encode())
        if ch.isspace():
            boundary=pos+1
        end=pos+1
        if (ch=='\n' or ch in '.!?' and text[end:end+1].isspace()) and text[start:end].strip():
            pass
        elif size>=600:
            if boundary>start+60:
                end=boundary
        else:
            continue
        tail=text[end:pos+1]
        ends.append(offset-len(tail.encode('utf-16-le'))//2)
        start=end
        size=len(tail.encode())
    if start<len(text):
        ends.append(offset)
    d=dict(root=root,ends=ends,batches=batches,done=0,rows=[],edits={},tries=0)
    parts=segments(text,d)
    first=size=0
    for i,part in enumerate(parts):
        length=len(js(part).encode())
        if i>first and (i-first>=8 or size+length>2400):
            batches.append([first,i])
            first,size=i,0
        size+=length
    if first<len(parts):
        batches.append([first,len(parts)])
    return d

def segments(text,d):
    raw=text.encode('utf-16-le')
    start=0
    parts=[]
    for end in d['ends']:
        check(start<end<=len(raw)//2,'Source offsets changed.')
        parts.append(raw[2*start:2*end].decode('utf-16-le'))
        start=end
    check(start*2==len(raw),'Incomplete source coverage.')
    return parts

def metadata(p):
    return {k:p[k] for k in ('language','cpp_standard','c_standard','compiler_flag','engineering_policy','approved_context','misra_status','patch','requirement_id','digest','diagramAudit','designFormat','virtualContextReview') if k in p}
