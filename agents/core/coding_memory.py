"""Resolve cited coding inputs against one verified Git workspace revision."""
import sqlite3
from contextlib import closing

from .base_agent import check


def approved_context(snapshot, project_id, payload):
    saved, revision = snapshot['saved'], snapshot['head']
    check(saved['project']['id'] == project_id, 'Coding context belongs to another project.')
    pipeline = saved['pipeline']
    history = {row['id']: row for row in pipeline['history']}
    with closing(sqlite3.connect(':memory:')) as index:
        index.execute('CREATE TABLE approved (id TEXT PRIMARY KEY, stage INTEGER, body TEXT)')
        for stage, reference in pipeline['approved'].items():
            decision = history.get(reference if isinstance(reference, str) else reference['id'])
            check(decision and decision.get('cmd') in ('approve', 'start')
                  and decision.get('actor') and decision.get('why'), 'Missing approval record.')
            rows = decision.get('register')
            entries = [(decision['id'] + '/' + row['id'], int(stage), row['text']) for row in rows] if rows else [
                (decision['id'], int(stage), decision['text'])]
            index.executemany('INSERT INTO approved VALUES (?, ?, ?)', entries)

        sources, citations = [], []
        requirement = payload['coding']
        requirement_ref = requirement['revision']
        if requirement_ref.split('@')[0] != requirement['requirement_id']:
            requirement_ref += '/' + requirement['requirement_id']
        linked = list(payload['sources'])
        if not any(source['id'] == requirement_ref for source in linked):
            linked.append(dict(id=requirement_ref, type='Software requirement', relation='implements'))
        for source in linked:
            # Aggregate workflows also send the approved item source.
            if source['id'] == pipeline.get('root'):
                row = history.get(source['id'], {})
                check(row.get('cmd') == 'start' and row.get('actor') and row.get('why')
                      and row.get('text') == pipeline['item'], 'Missing approved project source.')
                stage, body = -1, row['text']
            else:
                row = index.execute('SELECT stage, body FROM approved WHERE id = ?', (source['id'],)).fetchone()
                check(row, 'Coding input is absent from the current approved Git revision.')
                stage, body = row
            sources.append(dict(source, text=body, type=source.get('type', '').removesuffix(' · condensed context')))
            citations.append(dict(id=source['id'], stage=stage, text=body))

    check(any(row['stage'] == 5 for row in citations), 'Approved detailed design required.')
    check(any(row['stage'] == 2 and row['id'] == requirement_ref
              and row['text'] == requirement['requirement'] for row in citations),
          'Coding requirement does not match its approved Git artifact.')
    return dict(payload, sources=sources), dict(project=project_id, revision=revision, sources=citations)
