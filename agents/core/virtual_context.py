"""Bounded physical context for the existing checkpointed virtual source workflow."""
import json
import os

class ContextError(ValueError): pass
class InputOverflow(ContextError): pass
class OutputTruncated(ContextError): pass
class TokenAccountingError(ContextError): pass


def plan_payload(payload, resident=None):
    options = payload['options']
    # Conservative byte proxy, including the final schema and system text.
    estimated = sum(len(json.dumps(payload.get(k, ''), ensure_ascii=False).encode())
                    for k in ('system', 'prompt', 'format')) + 256
    cap = int(os.environ.get('TN_CONTEXT_CAP', '32768'))
    active = (resident or {}).get('context_length') or 0
    if active:
        cap = min(cap, active)
    output = options['num_predict']
    required = estimated + output + 256
    window = min(cap, max(options['num_ctx'], active, ((required + 1023)//1024)*1024))
    if required > window:
        raise InputOverflow('Final request exceeds physical context budget; partition approved work.')
    options['num_ctx'] = window
    return dict(context=window, reserved_output=output, estimated_input=estimated)


def validate_response(result, budget):
    reason = result.get('done_reason')
    if reason == 'length':
        raise OutputTruncated('Model output truncated; reduce work package or increase output reservation.')
    if reason != 'stop':
        raise ContextError('Model generation did not complete.')
    count = result.get('prompt_eval_count')
    output = result.get('eval_count')
    if type(count) is not int or count <= 0 or (output is not None and (type(output) is not int or output < 0)):
        raise TokenAccountingError('Invalid model token accounting.')
    if count > budget['context'] - budget['reserved_output'] or (output is not None and count + output > budget['context']):
        raise InputOverflow('Model reported input outside planned context budget.')


def fingerprint(value):
    import hashlib
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def pages(sources, max_bytes=1800):
    """Lossless pages with UTF-16 offsets; never cut a Unicode code point."""
    for index, source in enumerate(sources):
        text = source['text']
        if not isinstance(text, str) or not text or not source.get('id'):
            raise ContextError('Missing authoritative source.')
        digest = fingerprint(source)
        start = offset = pos = size = 0
        for i, char in enumerate(text):
            n = len(char.encode('utf-8'))
            if size + n > max_bytes and i > pos:
                yield dict(source, text=text[pos:i], context_page=dict(index=index, start=start, end=offset, digest=digest))
                pos, start, size = i, offset, 0
            size += n
            offset += len(char.encode('utf-16-le')) // 2
        yield dict(source, text=text[pos:], context_page=dict(index=index, start=start, end=offset, digest=digest))


def paged_draft(payload, state, infer, checkpoint, paused=lambda: False):
    """Checkpoint page-level drafts in the existing project workspace.

    Only independently reviewable textual drafts are supported. The result is
    explicitly a collection of proposals, not a globally verified artifact.
    """
    basis = fingerprint({k:v for k,v in payload.items() if k != 'variant'})
    job = state.get('virtualContext')
    if not job or job.get('basis') != basis:
        job = dict(basis=basis, rows={}, attempts={})
        state['virtualContext'] = job
    def run(page):
        key = fingerprint(page)
        if key in job['rows']:
            return [job['rows'][key]]
        if key in job.get('splits', {}):
            return split(page, job['splits'][key])
        if paused():
            raise ContextError('Virtual context paused; resume from checkpoint.')
        if job['attempts'].get(key,0) >= 3:
            raise ContextError('HOLD: virtual context page retry limit reached.')
        job['attempts'][key] = job['attempts'].get(key,0)+1
        checkpoint()
        request = dict(payload, sources=[page], instruction=payload.get('instruction','') +
            '\nDraft only obligations or tests supported by this exact source page. '
            'Do not assume absent dependencies. HOLD if essential context is missing. '
            'This is a partial proposal for human reconciliation.')
        try:
            result = infer(request)
        except (InputOverflow, OutputTruncated):
            text = page['text']
            if len(text) < 2:
                raise
            mid = len(text)//2
            job.setdefault('splits', {})[key] = mid
            checkpoint()
            return split(page, mid)
        if not result.get('text','').strip() or result['text'].upper().startswith('HOLD') or not result.get('model'):
            raise ContextError('HOLD: incomplete page proposal.')
        row = dict(page=page['context_page'], source=page['id'], text=result['text'], model=result['model'])
        job['rows'][key] = row
        checkpoint()
        return [row]
    def split(page, mid):
        text = page['text']
        meta = page['context_page']
        boundary = meta['start'] + len(text[:mid].encode('utf-16-le'))//2
        left = dict(page,text=text[:mid],context_page=dict(meta,end=boundary))
        right = dict(page,text=text[mid:],context_page=dict(meta,start=boundary))
        return run(left)+run(right)
    rows = []
    for page in pages(payload['sources']):
        rows.extend(run(page))
    # Exact coverage of each original source, including adaptive splits.
    for index, source in enumerate(payload['sources']):
        cursor = 0
        digest = fingerprint(source)
        for row in (r for r in rows if r['page']['index']==index):
            meta = row['page']
            if meta['start'] != cursor or meta['digest'] != digest:
                raise ContextError('HOLD: source coverage mismatch.')
            cursor = meta['end']
        if cursor != len(source['text'].encode('utf-16-le'))//2:
            raise ContextError('HOLD: incomplete source coverage.')
    return dict(text='\n\n'.join('[Source %s, UTF-16 %s:%s]\n%s' % (r['source'],r['page']['start'],r['page']['end'],r['text']) for r in rows), model=rows[0]['model'], virtualContextReview=dict(basis=basis,pages=len(rows),status='HUMAN_RECONCILIATION_REQUIRED'))
