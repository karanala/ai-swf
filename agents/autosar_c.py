"""Deterministic local checks and proposal format for Classic AUTOSAR C."""
import difflib,json,re,subprocess,tempfile
from pathlib import Path
from agents.core.policy_engine import POLICY_DIR,PolicyEngine

POLICY='classic-autosar-c'

def policy():return PolicyEngine(POLICY).policy

def layer_for(path,pol=None):
    pol=pol or policy();matches=[]
    for name,profile in pol['layer_profiles'].items():
        if any(glob_match(path,g) for g in profile['allow_write_globs']):matches.append(name)
    if len(matches)!=1:raise ValueError('Path must match exactly one Classic AUTOSAR C layer.')
    return matches[0]

def glob_match(path,glob):
    import fnmatch
    # Python fnmatch lets * cross slash. Respect the policy's segment boundaries.
    pattern='^'+re.escape(glob).replace(r'\*\*/',r'(?:.*/)?').replace(r'\*','[^/]*')+'$'
    return bool(re.fullmatch(pattern,path))

def check_paths(paths,pol=None):
    pol=pol or policy();layers=[]
    for path in paths:
        if not isinstance(path,str) or path.startswith('/') or '..' in path.split('/') or any(glob_match(path,g) for g in pol['global_file_boundaries']['deny_write_globs']):
            raise ValueError('Generated and out-of-project files are read-only.')
        layers.append(layer_for(path,pol))
    if not paths or (pol['global_file_boundaries']['forbid_cross_layer_writes_per_patch'] and len(set(layers))!=1):
        raise ValueError('Patch must target one declared AUTOSAR layer.')
    return layers[0]

def context(layer,requirement_id):
    p=policy();q=p['layer_profiles'][layer]
    return dict(role='classic_autosar_c_patch_generator',standard=p['profile']['coding_standard'],language=p['profile']['c_standard'],
        policy_id=p['policy_id'],layer=layer,requirement_id=requirement_id,allow_write_globs=q['allow_write_globs'],
        read_only_globs=q['read_only_globs'],required_headers=p['type_system']['required_headers'],
        allowed_primitive_types=p['type_system']['allowed_primitive_types'],hard_rules=[x['rule'] for x in p['shared_architecture_rules']]+[x['rule'] for x in q.get('layer_rules',[])],
        deviation_proposals='Never emit suppression comments. Report proposed deviations as structured JSON for human review.')

def validate_source(source,requirement_id,layer,paths):
    p=policy();check_paths(paths,p)
    if layer_for(paths[0],p)!=layer or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_.-]{2,79}',requirement_id):raise ValueError('Invalid C coding context.')
    if not source.strip() or len(source)>24000 or '\x00' in source:raise ValueError('Empty or oversized C source.')
    if re.search(r'(?i)MR23\s+(?:RULE|DIR)|NOLINT|PRQA|suppress',source):raise ValueError('Use deviation_proposals. Inline suppressions are forbidden.')
    if re.search(r'\b(?:malloc|calloc|realloc|free|alloca|setjmp|longjmp)\s*\(',source):raise ValueError('Dynamic allocation and nonlocal jumps are forbidden.')
    if re.search(r'\b(?:char|short|int|long|float|double|unsigned|signed)\b',re.sub(r'//[^\n]*|/\*.*?\*/',' ',source,flags=re.S)):
        raise ValueError('Use the policy approved AUTOSAR primitive types.')
    profile=p['layer_profiles'][layer]
    for include in re.findall(r'^\s*#\s*include\s*[<\"]([^>\"]+)',source,re.M):
        if any(include.startswith(prefix) for prefix in profile.get('forbidden_include_prefixes',[])):
            raise ValueError('Include crosses the selected AUTOSAR layer boundary.')
    if re.search(r'\b([A-Za-z_][A-Za-z0-9_]*)\s*\([^;]*\)\s*\{[^{}]*\b\1\s*\(',source):
        raise ValueError('Recursive function calls are forbidden.')
    if not re.search(r'(?://\s*@req|/\*\s*@req)\s+'+re.escape(requirement_id)+r'\b',source):raise ValueError('Missing requirement trace tag.')
    return True

def finish(draft,requirement_id,layer,paths,previous=''):
    if set(draft)!={'source','deviation_proposals'} or not isinstance(draft['source'],str) or not isinstance(draft['deviation_proposals'],list):raise ValueError('Invalid Classic AUTOSAR C response.')
    validate_source(draft['source'],requirement_id,layer,paths)
    diff=''.join(difflib.unified_diff(previous.splitlines(True),draft['source'].splitlines(True),'a/'+paths[0] if previous else '/dev/null','b/'+paths[0]))
    return dict(text=draft['source'],language='c11',c_standard='ISO/IEC 9899:2011',requirement_id=requirement_id,
                patch=dict(unified_diff=diff,deviation_proposals=draft['deviation_proposals']),misra_status='NOT_VERIFIED')

def compile_source(source,compiler='/usr/bin/clang'):
    with tempfile.TemporaryDirectory() as d:
        r=subprocess.run([compiler,'-std=c11','-pedantic-errors','-Wall','-Wextra','-Werror','-fsyntax-only','-x','c','-'],input=source.encode(),capture_output=True,timeout=15,cwd=d,env={'PATH':'/usr/bin:/bin','HOME':d})
        if r.returncode:raise ValueError('C11 compiler rejected source: '+r.stderr.decode(errors='replace')[:500])
        return True


def prepare(req,pol=None):
    pol=pol or policy();ctx=req.get('coding') or {};rid=ctx.get('requirement_id','')
    layer=ctx.get('layer') or 'APPLICATION_SWC'
    if layer not in pol['layer_profiles']:raise ValueError('Select a supported AUTOSAR layer.')
    stem=re.sub(r'[^A-Za-z0-9_]+','_',rid).strip('_').lower()
    paths=['src/'+{'APPLICATION_SWC':'swc','BSW':'bsw','CDD':'cdd'}[layer]+'/'+stem+'.c']
    check_paths(paths,pol)
    contract=json.loads((Path(__file__).parent/'contracts/autosar_c.json').read_text())
    prompt=dict(role='classic_autosar_c_patch_generator',standard=pol['profile']['coding_standard'],language=pol['profile']['c_standard'],
       requirement_id=rid,layer=layer,allowed_files=paths,read_only_files=pol['layer_profiles'][layer]['read_only_globs'],
       hard_rules=context(layer,rid)['hard_rules'],output_schema=contract['output'])
    return prompt,paths,layer
