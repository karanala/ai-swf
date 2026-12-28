"""Conservative source structure handling; original text is never rewritten."""
import re
from .records import plan, segments, js


def is_heading(text):
    return bool(re.fullmatch(r'(?:#{1,6}\s+)?(?:Description|Parameters|Return value|Return values|Syntax|Overview)', text.strip(), re.I))


def semantic_plan(text, root):
    """Merge obvious wrapped continuations, retaining UTF-16 source offsets."""
    d = plan(text, root)
    parts = segments(text, d)
    ends, merged = [], []
    for part, end in zip(parts, d['ends']):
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
