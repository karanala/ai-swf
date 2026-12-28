"""Resolve cited coding inputs against one verified Git workspace revision."""
import sqlite3
from contextlib import closing

from .base_agent import check
from .records import segment, segments

INPUT_TYPES = {
    0: 'Stakeholder requirement',
    1: 'System requirement',
    2: 'Software requirement',
    4: 'Interface contract',
}


def source_passages(pipeline, history, stakeholder_rows):
    root = pipeline.get('root')
    if not root:
        return []
    source = history.get(root, {})
    check(source.get('cmd') == 'start' and source.get('actor') and source.get('why')
          and source.get('text') == pipeline['item'], 'Missing approved project source.')
    doc = pipeline.get('doc')
    if not doc:
        return [(root, source['text'])]
    check(doc.get('root') == root, 'Source revision does not match the stakeholder register.')
    refs = [ref for row in stakeholder_rows for ref in row.get('refs', [])]
    parts = segments(source['text'], doc)
    check(refs and all(type(ref) is int and 0 <= ref < len(parts) for ref in refs),
          'Missing approved specification passage links.')
    return [(root + '/' + segment(ref), parts[ref]) for ref in sorted(set(refs))]


def approved_context(snapshot, project_id, payload):
    saved, revision = snapshot['saved'], snapshot['head']
    check(saved['project']['id'] == project_id, 'Coding context belongs to another project.')
    pipeline = saved['pipeline']
    history = {row['id']: row for row in pipeline['history']}
    records = {}
    with closing(sqlite3.connect(':memory:')) as index:
        index.execute('CREATE TABLE approved (id TEXT PRIMARY KEY, stage INTEGER, body TEXT)')
        index.execute('CREATE TABLE links (child TEXT, parent TEXT)')
        for stage, reference in pipeline['approved'].items():
            decision = history.get(reference if isinstance(reference, str) else reference['id'])
            check(decision and decision.get('cmd') in ('approve', 'start')
                  and decision.get('actor') and decision.get('why'), 'Missing approval record.')
            rows = decision.get('register')
            entries = [(decision['id'] + '/' + row['id'], row) for row in rows] if rows else [(decision['id'], decision)]
            for id_, row in entries:
                records[id_] = row
                index.execute('INSERT INTO approved VALUES (?, ?, ?)', (id_, int(stage), row['text']))
                upstream = row.get('links', decision.get('sources', []))
                index.executemany('INSERT INTO links VALUES (?, ?)', [(id_, link['id']) for link in upstream])

        sources, citations = [], []
        seen = set()

        def add(source, stage, body):
            if source['id'] not in seen:
                sources.append(dict(source, text=body, type=source.get('type', '').removesuffix(' · condensed context')))
                citations.append(dict(id=source['id'], stage=stage, text=body))
                seen.add(source['id'])

        requirement = payload['coding']
        requirement_ref = requirement['revision']
        if requirement_ref.split('@')[0] != requirement['requirement_id']:
            requirement_ref += '/' + requirement['requirement_id']
        linked = list(payload['sources'])
        if not any(source['id'] == requirement_ref for source in linked):
            linked.append(dict(id=requirement_ref, type='Software requirement', relation='implements'))
        design_ids = []
        for source in linked:
            if source['id'] == pipeline.get('root'):
                continue
            row = index.execute('SELECT stage, body FROM approved WHERE id = ?', (source['id'],)).fetchone()
            check(row, 'Coding input is absent from the current approved Git revision.')
            stage, body = row
            add(source, stage, body)
            if stage == 5:
                design_ids.append(source['id'])
        check(design_ids, 'Approved detailed design required.')
        check(any(row['stage'] == 2 and row['id'] == requirement_ref
                  and row['text'] == requirement['requirement'] for row in citations),
              'Coding requirement does not match its approved Git artifact.')

        traced_requirement = False
        for design in design_ids:
            ancestors = index.execute('''
                WITH RECURSIVE upstream(id) AS (
                    SELECT ? UNION SELECT links.parent FROM links JOIN upstream ON links.child = upstream.id
                )
                SELECT approved.id, stage, body FROM approved JOIN upstream USING (id)
                WHERE stage IN (0, 1, 2, 4) ORDER BY stage, approved.id
            ''', (design,)).fetchall()
            traced_requirement |= any(id_ == requirement_ref for id_, _, _ in ancestors)
            for id_, stage, body in ancestors:
                add(dict(id=id_, type=INPUT_TYPES[stage], relation='approved upstream'), stage, body)
        if pipeline.get('doc'):
            check(traced_requirement, 'Detailed design does not trace to the coding requirement.')
            check(any(row['stage'] == 4 for row in citations), 'Missing approved interface contract trace.')
        else:
            # Aggregate projects have only one record per stage, including older snapshots
            # whose approval records do not carry explicit per-unit links.
            for id_, stage, body in index.execute('SELECT id, stage, body FROM approved WHERE stage IN (0, 1, 4) ORDER BY stage, id'):
                add(dict(id=id_, type=INPUT_TYPES[stage], relation='approved upstream'), stage, body)

        stakeholders = [records[row['id']] for row in citations if row['stage'] == 0]
        for id_, body in source_passages(pipeline, history, stakeholders):
            add(dict(id=id_, type='Approved specification', relation='source evidence'), -1, body)

    return dict(payload, sources=sources), dict(project=project_id, revision=revision, sources=citations)
