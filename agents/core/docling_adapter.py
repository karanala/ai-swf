"""Read-only structured evidence index. Never substitutes for authoritative source."""
import hashlib
import json
import re
from pathlib import Path

DEFAULT_PROFILE = r'\bSWS_[A-Za-z0-9]+_(?:CONSTR_)?\d+\b'


def load_document(path):
    path = Path(path)
    raw = path.read_bytes()
    if path.suffix.lower() == '.json':
        doc = json.loads(raw)
    else:
        from docling.document_converter import DocumentConverter
        doc = DocumentConverter().convert(str(path)).document.export_to_dict()
        if path.read_bytes() != raw:
            raise ValueError('Source changed during conversion')
    if doc.get('schema_name') != 'DoclingDocument':
        raise ValueError('Expected DoclingDocument')
    return doc, hashlib.sha256(raw).hexdigest()


def evidence_index(doc, pattern=DEFAULT_PROFILE):
    """Classify explicit delimited definitions conservatively; retain all elements."""
    regex = re.compile(pattern)
    rows, definitions, references = [], [], []
    active = None
    for item in doc['texts']:
        text = item['text']
        ref = item['self_ref']
        row = dict(ref=ref, text=text, label=item['label'], parent=item.get('parent'), prov=item.get('prov', []))
        rows.append(row)
        ids = [m.group() for m in regex.finditer(text)]
        start = re.match(r'^\s*\[([^\]]+)\][^⌈]*⌈', text)
        if start and regex.fullmatch(start.group(1)):
            if active:
                definitions.append(active)
            active = dict(id=start.group(1), refs=[], complete=False)
        if active:
            active['refs'].append(ref)
            if '⌋' in text:
                active['complete'] = True
                definitions.append(active)
                active = None
        for identifier in ids:
            if not (start and identifier == start.group(1) and regex.fullmatch(identifier)):
                references.append(dict(id=identifier, ref=ref))
    if active:
        definitions.append(active)
    return dict(elements=rows, definitions=definitions, references=references, tables=doc.get('tables', []), groups=doc.get('groups', []))


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('output')
    parser.add_argument('--pattern', default=DEFAULT_PROFILE)
    parser.add_argument('--docling-json', action='store_true', help='Export Docling JSON for project intake instead of the preview index.')
    args = parser.parse_args()
    doc, digest = load_document(args.source)
    if args.docling_json:
        with open(args.output, 'x', encoding='utf-8') as stream:
            json.dump(doc, stream, ensure_ascii=False)
        print('Docling JSON ready for project intake.')
        return
    index = evidence_index(doc, args.pattern)
    index['input_sha256'] = digest
    with open(args.output, 'x', encoding='utf-8') as stream:
        json.dump(index, stream, ensure_ascii=False)
    print('Elements:', len(index['elements']), 'Definition candidates:', len(index['definitions']), 'Complete:', sum(d['complete'] for d in index['definitions']))


if __name__ == '__main__':
    main()
