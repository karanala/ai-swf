"""Validate extracted semantics against the original words before rendering."""
import json
import re

from .base_agent import check
from .records import norm

CLASSIFICATIONS = ('normative', 'descriptive', 'definition', 'heading', 'ambiguous')
MODAL = re.compile(r'\b(?:shall|must)(?:\s+not)?\b', re.I)
OBLIGATION_FIELDS = ('evidence', 'actor', 'modality', 'action')


def is_advisory(text):
    """Recognize explicit recommendations and permissions without upgrading them."""
    return (bool(re.search(r'\b(?:should|may)\b', text,re.I))
            and not MODAL.search(text)
            and not re.search(r'\bmay\s+not\b',text,re.I))


def response_schema(keys):
    obligation = dict(type='object', required=list(OBLIGATION_FIELDS), additionalProperties=False,
                      properties={key: dict(type='string') for key in OBLIGATION_FIELDS})
    entry = dict(type='object', required=['classification', 'obligations'], additionalProperties=False,
                 properties=dict(classification=dict(type='string', enum=list(CLASSIFICATIONS)),
                                 obligations=dict(type='array', items=obligation)))
    return dict(type='object', properties={key: entry for key in keys},
                required=keys, additionalProperties=False)


def render_rows(text, sources, config):
    def unique(pairs):
        check(len(pairs)==len(dict(pairs)), 'Duplicate source or semantic field.')
        return dict(pairs)

    parsed = json.loads(text, object_pairs_hook=unique)
    check(isinstance(parsed, dict) and set(parsed)=={row['id'] for row in sources},
          'Structured extraction must return every supplied source ID exactly once.')
    renders = {}
    modals = config['modal_rendering']
    for source in sources:
        key = source['id']
        body = norm(source['text'])
        row = parsed[key]
        label = key+' · '
        check(isinstance(row,dict) and set(row)=={'classification','obligations'}
              and row['classification'] in CLASSIFICATIONS and isinstance(row['obligations'],list),
              label+'Invalid classified requirement record.')
        kind, obligations = row['classification'], row['obligations']
        check(kind!='ambiguous',label+'Ambiguous source obligation. Review its source context.')
        if kind!='normative':
            check(not obligations and not MODAL.search(body),
                  label+'Explicit obligation cannot be dropped or classed as background.')
            renders[key]=[]
            continue
        check(obligations,label+'Normative source requires at least one evidenced obligation.')
        covered = set()
        statements = []
        for obligation in obligations:
            check(isinstance(obligation,dict) and set(obligation)==set(OBLIGATION_FIELDS)
                  and all(isinstance(v,str) and v.strip() for v in obligation.values()),
                  label+'Incomplete actor, modality, action or source evidence.')
            evidence, actor, modality, action = (norm(obligation[field]) for field in OBLIGATION_FIELDS)
            start = body.find(evidence)
            check(start>=0,label+'Evidence is absent from the cited source.')
            check(not re.search(r'\bthe following\b[^:.;]*[.:]?$',evidence,re.I),
                  label+'This obligation refers to a list outside its cited span. Review the governing sentence and list together.')
            check(modality.lower() in modals and norm(actor+' '+modality+' '+action)==evidence,
                  label+'Actor, modality and action must preserve the exact cited words.')
            # No partial sentences. Keep dependent conditions, numbers and alternatives.
            prefix=body[:start].rstrip()
            suffix=body[start+len(evidence):].lstrip()
            check((not prefix or prefix.endswith(('.', '!', '?')))
                  and (not suffix or evidence.endswith(('.', '!', '?'))),
                  label+'Evidence excludes part of its source sentence. Review the full obligation.')
            offsets={start+m.start() for m in MODAL.finditer(evidence)}
            check(len(offsets)==1 and not covered.intersection(offsets),
                  label+'Duplicate or compound obligation needs semantic review.')
            covered.update(offsets)
            rendered=evidence if modality.lower().startswith('shall') else actor+' '+modals[modality.lower()]+' '+action
            check(len(rendered)<=config['statement_limit'],label+'Over statement limit. Review without dropping constraints.')
            statements.append(rendered)
        check(covered=={m.start() for m in MODAL.finditer(body)},label+'Explicit source obligations were omitted.')
        renders[key]=statements
    return renders


def preserve_conditioned_requirement(source, root, config):
    """Keep a clearly delimited source obligation and annotate its literal fields."""
    evidence=source['text']
    text=norm(evidence)
    # Narrow first slice: a leading "For ..." applicability clause followed
    # by one explicit shall obligation. Unknown structures go to review.
    match=re.fullmatch(
        r'(?P<applicability>For [^,;.!?]+), (?P<actor>[^,;.!?]+?) '
        r'(?P<modality>shall(?: not)?) (?P<action>.+[.!?])',
        text,re.I)
    if (not match or len(text)>config['statement_limit']
            or len(MODAL.findall(text))!=1
            or re.search(r'[.!?]\s+\S',text)
            or re.search(r'\bthe following\b[^:.;]*[.:]?$',text,re.I)):
        return None
    return dict(match.groupdict(),text=text,evidence=evidence,citation=root+'/'+source['id'])
