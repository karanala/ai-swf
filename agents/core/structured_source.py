"""Local Docling JSON intake and immutable, bounded source projection."""
from collections import Counter
import hashlib
import json
import re

from .base_agent import check
from .docling_adapter import DEFAULT_PROFILE
from .document_intelligence import is_heading
from .records import js, segments

MAX_JSON = 32 * 1024 * 1024
MAX_BLOCK = 600
START = re.compile(r'^\s*\[([^\]]+)\][^⌈]*⌈')
MODAL = re.compile(r'\b(shall|must|required|should|may|can|will|not)\b', re.I)


def digest(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def ordered_elements(doc):
    """Follow the document tree, including orphan/furniture evidence once."""
    nodes = {}
    for key in ('texts', 'tables', 'groups', 'pictures', 'key_value_items', 'form_items'):
        for i, item in enumerate(doc.get(key, [])):
            ref = f'#/{key}/{i}'
            check(isinstance(item, dict) and item.get('self_ref') == ref,
                  'Invalid Docling element reference.')
            nodes[ref] = (key, item)
    seen = set()
    result = []
    def walk(root):
        stack = list(reversed(root.get('children', [])))
        while stack:
            link = stack.pop()
            ref = link.get('$ref') if isinstance(link, dict) else None
            check(ref in nodes, 'Invalid Docling child reference.')
            if ref in seen:
                continue
            seen.add(ref)
            key, item = nodes[ref]
            if key in ('texts', 'tables'):
                result.append((key, item))
            stack.extend(reversed(item.get('children', [])))
    walk(doc.get('body', {}))
    walk(doc.get('furniture', {}))
    orphan_count = len(nodes) - len(seen)
    for ref, (key, item) in nodes.items():
        if ref not in seen:
            walk({'children': [{'$ref': ref}]})
    return result, orphan_count


def element_rows(doc):
    ordered, orphans = ordered_elements(doc)
    rows = []
    for key, item in ordered:
        meta = dict(ref=item['self_ref'], label=item.get('label', key),
                    parent=item.get('parent'), prov=item.get('prov', []))
        if key == 'texts':
            check(isinstance(item.get('text'), str), 'Invalid Docling text.')
            rows.append(dict(meta, text=item['text']))
        else:
            # Keep cell coordinates, spans and text; never invent a flattened table
            # interpretation. Each cell is a separate reviewable source block.
            cells = item.get('data', {}).get('table_cells', [])
            check(isinstance(cells, list), 'Invalid Docling table cells.')
            for i, cell in enumerate(cells):
                check(isinstance(cell.get('text'), str), 'Invalid Docling table cell.')
                pos = {k: cell[k] for k in ('start_row_offset_idx', 'end_row_offset_idx',
                       'start_col_offset_idx', 'end_col_offset_idx', 'row_span', 'col_span',
                       'column_header', 'row_header') if k in cell}
                rows.append(dict(meta, label='table_cell', cell=i, position=pos, text=cell['text']))
    return rows, orphans


def bounded(text):
    """Split at whitespace if possible; exact Unicode reconstruction."""
    start = 0
    while start < len(text):
        size, end, space = 0, start, start
        while end < len(text):
            char = text[end]
            size += len(char.encode('utf-8'))
            if size > MAX_BLOCK:
                break
            end += 1
            if char.isspace():
                space = end
        if end < len(text) and space-start >= (end-start)//2 and space > start:
            end = space
        yield text[start:end]
        start = end



def prepare_structured(raw, pattern=DEFAULT_PROFILE):
    check(isinstance(raw, str) and 0 < len(raw.encode('utf-8')) <= MAX_JSON,
          'Docling JSON must be UTF-8 and at most 32 MiB.')
    doc = json.loads(raw)
    check(isinstance(doc, dict) and doc.get('schema_name') == 'DoclingDocument',
          'Expected DoclingDocument JSON.')
    regex = re.compile(pattern)
    rows, orphans = element_rows(doc)
    check(rows and any(r['text'].strip() for r in rows), 'Docling document has no text or table cells.')
    check(all('\0' not in r['text'] for r in rows), 'Docling source contains a null character.')
    definitions, references = [], []
    active = None
    for i, row in enumerate(rows):
        text = row['text']
        starts = START.match(text)
        identifier = starts.group(1) if starts and regex.fullmatch(starts.group(1)) else None
        # A new heading or definition terminates an unclosed candidate; it is
        # retained as incomplete, never promoted to a confirmed requirement.
        if active is not None and (identifier or (row['label'] in ('title', 'section_header') and
                re.match(r'^\s*\d+(?:\.\d+)+\s+\S', text) and not MODAL.search(text))):
            active = None
        if identifier:
            active = len(definitions)
            definitions.append(dict(id=identifier, elements=[], complete=False))
        row['definition'] = active
        if active is not None:
            definitions[active]['elements'].append(i)
            if '⌋' in text:
                definitions[active]['complete'] = True
                active = None
        for match in regex.finditer(text):
            if identifier and starts.start(1) == match.start():
                continue
            references.append(dict(id=match.group(), element=i, offsetCodepoint=match.start()))
    # A complete delimited definition is kept together whenever it fits.
    # Other elements retain their own boundaries. All text is still reviewed.
    parts, mapping, elements = [], [], []
    offset = 0
    for i, row in enumerate(rows):
        value = row.pop('text') + '\n'
        definition = row.pop('definition')
        start = offset
        offset += len(value.encode('utf-16-le')) // 2
        elements.append(dict(row, start=start, end=offset))
        reference_only = bool(regex.search(value) and not re.sub(r'[\s,;\[\]().]+', '', regex.sub('', value)))
        skip = definition is None and (not value.strip() or reference_only or is_heading(value) or
                 (row['label'] in ('title', 'section_header') and
                  bool(re.match(r'^\s*\d+(?:\.\d+)*\s+\S', value)) and
                  not MODAL.search(value) and not regex.search(value)))
        for piece in bounded(value):
            if (parts and definition is not None and
                    mapping[-1]['definition'] == definition and
                    len((parts[-1]+piece).encode('utf-8')) <= MAX_BLOCK):
                parts[-1] += piece
                if mapping[-1]['elements'][-1] != i:
                    mapping[-1]['elements'].append(i)
            else:
                parts.append(piece)
                mapping.append(dict(elements=[i], definition=definition, skip=skip))
    # Do not leave trailing whitespace removed by the ordinary source review.
    # The original final newline remains part of the structured projection.
    item = ''.join(parts)
    ends, cursor = [], 0
    for part in parts:
        cursor += len(part.encode('utf-16-le')) // 2
        ends.append(cursor)
    warnings = []
    if orphans:
        warnings.append(f'{orphans} unreachable elements appended in array order.')
    for key in ('pictures', 'key_value_items', 'form_items'):
        if doc.get(key):
            warnings.append(f'{len(doc[key])} {key}: non-text payload is retained only in the original JSON; review it separately.')
    incomplete = sum(not row['complete'] for row in definitions)
    if incomplete:
        warnings.append(f'{incomplete} unclosed definition candidates; original IDs are not assigned to their drafts.')
    duplicate = sum(n>1 for n in Counter(row['id'] for row in definitions).values())
    if duplicate:
        warnings.append(f'{duplicate} repeated definition IDs; reconcile before approval.')
    if not any(row.get('prov') for row in elements):
        warnings.append('No page provenance supplied by Docling. Retain the original source separately.')
    groups=[{k:g[k] for k in ('self_ref','parent','children','name','label','content_layer') if k in g}
            for g in doc.get('groups',[])]
    meta = dict(schema=1, name=str(doc.get('name', 'Document')),
                doclingVersion=str(doc.get('version','')), groups=groups, inputSha256=digest(raw),
                textSha256=digest(item), identifierPattern=pattern, ends=ends, segments=mapping,
                elements=elements, definitions=definitions, references=references, warnings=warnings)
    return dict(item=item, structuredSource=meta)


def structured_plan(item, meta, root):
    check(meta.get('schema') == 1 and meta.get('textSha256') == digest(item),
          'Structured evidence no longer matches the source. Import a new document.')
    ends, mapping = meta['ends'], meta['segments']
    d = dict(root=root, ends=list(ends), batches=[], done=0, rows=[], edits={}, tries=0,
             structuredDigest=digest(js(meta)))
    parts = segments(item, d)
    check(len(mapping) == len(parts), 'Invalid structured segment mapping.')
    first = size = 0
    original_ids, skipped = {}, []
    for i, (part, row) in enumerate(zip(parts, mapping)):
        length = len(js(part).encode())
        if i > first and (i-first >= 8 or size+length > 2400):
            d['batches'].append([first,i])
            first, size = i, 0
        size += length
        check(row['elements'] and all(0 <= j < len(meta['elements']) for j in row['elements']),
              'Invalid evidence element link.')
        ref = row['definition']
        if ref is not None:
            check(0 <= ref < len(meta['definitions']), 'Invalid definition link.')
            if meta['definitions'][ref]['complete']:
                original_ids[str(i)] = meta['definitions'][ref]['id']
        if row['skip']:
            skipped.append(i)
    if first < len(parts):
        d['batches'].append([first,len(parts)])
    d.update(originalIds=original_ids, skipped=skipped)
    return d
