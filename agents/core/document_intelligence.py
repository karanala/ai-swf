"""Conservative source structure handling; original text is never rewritten."""
import re
from .records import plan, segments, js, norm, segment


def is_heading(text):
    return bool(re.fullmatch(r'(?:#{1,6}\s+)?(?:Description|Parameters|Return value|Return values|Syntax|Overview)', text.strip(), re.I))


def is_layout_marker(text):
    return not text.strip() or bool(re.fullmatch(r'(?:[•▪◦‣●◆]|[-*+]|[0-9]+[.)])',text.strip()))


def is_pdf_control_span(text):
    """Recognize control-only extraction noise without dropping mixed-content spans."""
    return bool(re.fullmatch(r'[\x00-\x1f\x7f ]+', text) and text.strip())


def module_diagram_context(parts, start, end, root):
    """Recognize repeated PDF UML module labels without changing span boundaries."""
    def pair(index):
        return (0 <= index < len(parts) - 1
                and parts[index].strip() == '«module»'
                and re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*', parts[index+1].strip()))

    context = {}
    for index in range(start, end):
        if ((pair(index) and (pair(index-2) or pair(index+2)))
                or (pair(index-1) and (pair(index-3) or pair(index+1)))
                or (re.fullmatch(r'[\x01-\x08\s]+', parts[index]) and parts[index].strip()
                    and pair(index-2) and pair(index-4))):
            key = segment(index)
            context[key] = dict(citation=root+'/'+key, classification='diagram context')
    return context


def split_signature_context(parts, start, end, root):
    """Recognize wrapped call labels with typed arguments and no prose."""
    identifier = r'[A-Za-z_][A-Za-z_0-9]*'
    argument = rf'(?:const +)?{identifier}(?: *[*&]+)?'
    opening = rf'{identifier}\( *{argument}(?: *, *{argument})* *,'
    closing = rf'{argument}(?: *, *{argument})* *\)(?: *: *(?:{identifier})?)?'
    context = {}
    for index in range(max(0, start-2), min(end, len(parts)-1)):
        first, second = (part.strip() for part in parts[index:index+2])
        if (not re.fullmatch(opening, first) or not re.fullmatch(closing, second)
                or re.search(r'\b(?:shall|must|should|may)\b', first+' '+second, re.I)):
            continue
        stop = index + 2
        if second.endswith(':'):
            if stop >= len(parts) or not re.fullmatch(identifier, parts[stop].strip()):
                continue
            if parts[stop].strip().lower() in ('shall','must','should','may'):
                continue
            stop += 1
        citations = [root+'/'+segment(pos) for pos in range(index, stop)]
        for pos in range(max(start,index), min(end,stop)):
            key = segment(pos)
            context[key] = dict(citation=root+'/'+key, citations=citations,
                                classification='diagram signature')
    return context


def attach_lists(parts, offsets):
    """Keep an explicit list introduction and its bullet lines in one source span."""
    merged, ends = [], []
    index = 0
    while index < len(parts):
        part = parts[index]
        end = index + 1
        if part.rstrip().endswith(':') or re.search(r'\bthe following\b',part,re.I):
            marker = next((n for n in range(end,min(end+2,len(parts))) if is_layout_marker(parts[n])),None)
            if marker is not None:
                cursor=marker
                while cursor+1<len(parts) and is_layout_marker(parts[cursor]):
                    body=parts[cursor+1]
                    if is_heading(body) or is_layout_marker(body) or not body.strip():
                        break
                    cursor+=2
                if cursor>marker and len(''.join(parts[index:cursor]).encode())<=1800:
                    end=cursor
        merged.append(''.join(parts[index:end]))
        ends.append(offsets[end-1])
        index=end
    return merged,ends


def scope_exclusions(parts, start, end, root):
    """Join explicit negative applicability notes without reassigning source IDs."""
    records = []
    index = start
    while index < end:
        first = index
        text = norm(parts[index])
        index += 1
        if not re.search(r'\b(?:do|does) not apply to\b',text,re.I):
            continue
        if re.search(r'\b(?:shall|must)\b',text,re.I):
            continue
        # The split must occur at an explicit unfinished applicability clause.
        if re.search(r'\b(?:do|does) not apply to$',text,re.I):
            if index >= len(parts):
                continue
            continuation = norm(parts[index])
            if (not continuation or len(continuation)>240 or is_layout_marker(continuation)
                    or re.search(r'\b(?:shall|must)\b|[.!?]\s+\S',continuation,re.I)):
                continue
            joined = norm(parts[first]+parts[index])
            if not joined.endswith(('.', '!', '?')):
                continue
            text=joined
            index += 1
        if (not text.endswith(('.', '!', '?'))
                or re.search(r'[.!?]\s+\S',text)
                or not re.search(r'\b(?:do|does) not apply to\s+\w',text,re.I)):
            continue
        refs=list(range(first,index))
        records.append(dict(text=text,refs=refs,citations=[root+'/'+segment(n) for n in refs]))
    return records,max([end]+[row['refs'][-1]+1 for row in records])


def semantic_plan(text, root):
    """Merge obvious wrapped continuations, retaining UTF-16 source offsets."""
    d = plan(text, root)
    parts,offsets = attach_lists(segments(text,d),d['ends'])
    ends, merged = [], []
    for part, end in zip(parts, offsets):
        previous = merged[-1].rstrip() if merged else ''
        continuation = bool(previous and previous[-1] not in '.!?;:' and
                            not is_heading(previous) and not is_heading(part) and
                            re.match(r'[a-z]', part.lstrip()) and
                            len((merged[-1] + part).encode()) <= 600)
        if continuation:
            merged[-1] += part
            ends[-1] = end
        else:
            merged.append(part)
            ends.append(end)
    batches, first, size = [], 0, 0
    for i, part in enumerate(merged):
        length = len(js(part).encode())
        if i > first and (i-first >= 8 or size+length > 2400):
            batches.append([first, i])
            first, size = i, 0
        size += length
    if first < len(merged):
        batches.append([first, len(merged)])
    d.update(ends=ends, batches=batches)
    return d
