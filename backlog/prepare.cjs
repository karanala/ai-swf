// Proposal — Offline backlog compiler. No network, Git, shell commands or credential handling.
'use strict'
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const file = name => path.join(__dirname, name)
const doc = name => fs.readFileSync(file('../docs/'+name), 'utf8')
const range = (prefix,n,width=2) => Array.from({length:n},(_,i)=>prefix+String(i+1).padStart(width,'0'))
const cells = line => line.split('|').slice(1,-1).map(x=>x.trim())
const join = xs => xs.join(' ') || 'None'
const lines = rows => rows.map(r=>JSON.stringify(r)).join('\n')+(rows.length?'\n':'')
const csv = rows => rows.map(row=>row.map(v=>{
  const s=String(v)
  assert(!/^[=+@\-\t\r]/.test(s),'Unsafe spreadsheet field')
  return '"'+s.replaceAll('"','""')+'"'
}).join(',')).join('\r\n')+'\r\n'
const epics=[], stories=[], edges=[]
const covered = new Set()
const required = [
  ...range('UC',11), ...range('R',19), ...range('E',14),
  ...range('OQ',9,1).filter(x=>x!=='OQ4'),
  ...Array.from(doc('02-agents.md').matchAll(/^\| [^|]* · ([a-z]+\.[a-z]+) \|/gm),m=>m[1])
]
assert.equal(required.length,68)
let parent
for(const line of doc('07-backlog.md').split('\n')){
  if(/^\| EP-\d+ \|/.test(line)){
    const [key,title,story,exit] = cells(line)
    assert(cells(line).length===4 && title && story && exit)
    epics.push({key,title,story,exit,type:'Epic',needs:[],children:[]})
  }
  if(/^### EP-/.test(line)){
    parent=epics.find(e=>line==='### '+e.key+' · '+e.title)
    assert(parent,line)
  }
  if(!/^\| \d+ \|/.test(line))continue
  const [n,title,goal,preds,a,b,trace]=cells(line)
  const key='TN-'+n
  assert(parent && cells(line).length===7 && cells(line).every(Boolean) && a!==b,key)
  const needs=preds==='-'?[]:preds.split(' ').map(id=>'TN-'+id)
  assert.equal(new Set(needs).size,needs.length,key)
  for(const k of needs)assert(stories.some(s=>s.key===k),key+' needs an earlier story '+k)
  for(const t of trace.split(' ')){
    assert(required.includes(t),'Unknown trace reference '+t)
    covered.add(t)
  }
  const story='As the pilot engineer, I want to '+goal+'.'
  stories.push({type:'Story',key,parent:parent.key,title,story,a,b,trace,needs})
  parent.children.push(key)
  edges.push({kind:'child',target:parent.key,related:key})
  for(const k of needs)edges.push({kind:'blocked_by',target:key,related:k})
}
assert.deepEqual(epics.map(s=>s.key),range('EP-',9))
assert.deepEqual(stories.map(s=>s.key),range('TN-',49,3))
assert.deepEqual(epics[0].children,range('TN-',6,3))
assert.deepEqual([...covered].sort(),required.sort())
const upstream=new Set()
function visit(k){
  if(upstream.has(k))return
  upstream.add(k)
  stories.find(s=>s.key===k).needs.forEach(visit)
}
visit('TN-049')
assert.equal(upstream.size,stories.length,'Unconnected story')
for(const e of epics) {
  assert(e.children.length)
  const members=stories.filter(s=>s.parent===e.key)
  e.trace=join([...new Set(members.flatMap(s=>s.trace.split(' ')))])
  e.needs=[...new Set(members.flatMap(s=>s.needs.map(k=>stories.find(t=>t.key===k).parent)).filter(k=>k!==e.key))]
  e.a=e.exit
  e.b='Complete all child criteria with local evidence and review.'
}
const items=[...epics,...stories]
const labels = ['Label','Key','Kind','Parent','BuildOrder','Title','UserStoryOrOutcome','AcceptanceA','AcceptanceB','NeedsOrUpstreamEpics','Children','Trace','Owner','InitialState']
const row = s=>['Proposal',s.key,s.type,s.parent||'',s.parent?Number(s.key.slice(3)):'',s.title,s.story,s.a,s.b,join(s.needs),join(s.children||[]),s.trace,'pilot-engineer',s.parent?(s.needs.length?'Waiting':'First in queue'):'Planned']
const payloads = items.map(s=>({
  title:'['+s.key+'] '+s.title,
  body:[
    '<!-- teamingneers:phase7:'+s.key+' -->',
    '**Proposal — '+s.type+' · '+s.key+' · Pilot engineer**',
    s.story,
    s.parent?'**Parent** '+s.parent+'  \n**Direct prerequisites** '+join(s.needs):
      '**Upstream epics for context** '+join(s.needs)+'  \n**Children** '+join(s.children),
    '### Acceptance criteria\n\n- [ ] '+s.a+'\n- [ ] '+s.b,
    '**Trace** '+s.trace,
    '**Completion** Record the revision, offline reproduction, positive and negative checks, affected links and human rationale locally. Keep evaluation fixtures separate from product evidence. Keep mandatory holds open.',
    '**Scope** Fully local educational SIL. No cloud model, unattended protected change, independent self-approval or external transmission. Issue closure grants no engineering authority. Open decisions remain to be confirmed.'
  ].join('\n\n')
}))
const edgeKey=e=>[e.kind,e.target,e.related].join('/')
const edgeSet=new Set(edges.map(edgeKey))
assert.equal(edgeSet.size,edges.length)
const outputs={
 'queue.csv':csv([labels,...items.map(row)]),
 'github-issues.jsonl':lines(payloads),
 'github-relations.csv':csv([['Label','RelationKey','Kind','Target','Related'],...edges.map(e=>['Proposal',edgeKey(e),e.kind,e.target,e.related])])
}

// Convert a reconciled local ID map into unsent requests. Reject ambiguous identity.
function plan(state) {
  const {repository,issues,linked}=state
  assert(typeof repository==='string' && /^[A-Za-z0-9][A-Za-z0-9-]*\/[A-Za-z0-9_.-]+$/.test(repository))
  assert(!['.','..'].includes(repository.split('/')[1]))
  assert(issues && typeof issues==='object' && !Array.isArray(issues) && Array.isArray(linked))
  const numbers=new Set(), ids=new Set()
  for(const [key,value] of Object.entries(issues)){
    assert(items.some(s=>s.key===key),'Unknown local issue key')
    const {number,id}=value
    assert([number,id].every(n=>Number.isSafeInteger(n)&&n>0),'Positive numeric issue number and ID required')
    assert(!numbers.has(number)&&!ids.has(id),'Duplicate issue number or ID')
    numbers.add(number);ids.add(id)
  }
  const done=new Set(linked)
  assert.equal(done.size,linked.length)
  for(const k of done){
    assert(edgeSet.has(k),'Unknown edge')
    const [,target,related]=k.split('/')
    assert(issues[target]&&issues[related],'Reconcile issue IDs before marking a link complete')
  }
  const base='/repos/'+repository+'/issues'
  const requests=[]
  for(const [i,item] of items.entries()){
    if(!issues[item.key])requests.push({key:item.key,method:'POST',path:base,body:payloads[i]})
  }
  if(requests.length)return requests
  for(const edge of edges) {
    const key=edgeKey(edge)
    if(done.has(key))continue
    const target=issues[edge.target],related=issues[edge.related]
    const child=edge.kind==='child'
    requests.push({key,method:'POST',path:base+'/'+target.number+(child?'/sub_issues':'/dependencies/blocked_by'),
      body:child?{sub_issue_id:related.id}:{issue_id:related.id}})
  }
  return requests
}
function selfTest(){
  const state={repository:'example/offline-fixture',issues:{},linked:[]}
  assert.equal(plan(state).length,items.length)
  items.forEach((s,i)=>state.issues[s.key]={number:i+101,id:i+9001})
  const next=plan(state)
  assert.equal(next.length,edges.length)
  assert.deepEqual(next[0],{key:'child/EP-01/TN-001',method:'POST',path:'/repos/example/offline-fixture/issues/101/sub_issues',body:{sub_issue_id:9010}})
  assert.deepEqual(next.find(r=>r.key==='blocked_by/TN-002/TN-001'),
    {key:'blocked_by/TN-002/TN-001',method:'POST',path:'/repos/example/offline-fixture/issues/111/dependencies/blocked_by',body:{issue_id:9010}})
  state.linked=next.map(x=>x.key)
  assert.equal(plan(state).length,0)
  state.linked=[]
  delete state.issues['TN-049']
  assert.deepEqual(plan(state).map(x=>x.key),['TN-049'])
  state.issues['TN-049']=state.issues['TN-048']
  assert.throws(()=>plan(state),/Duplicate/)
}
selfTest()
const [mode='check',arg] = process.argv.slice(2)
if(mode==='build')for(const [name,data] of Object.entries(outputs))fs.writeFileSync(file(name),data)
for(const [name,data] of Object.entries(outputs))assert.equal(fs.readFileSync(file(name),'utf8'),data,'Regenerate '+name)
if(['check','build'].includes(mode)){
  console.log('Fact — '+epics.length+' epics, '+stories.length+' stories, '+(edges.length-stories.length)+' prerequisite links and '+stories.length+' parent links verified.')
  console.log('Fact — Coverage, ordering, offline request planning and resume checks passed. No requests sent.')
}else if(mode==='plan' && arg){
  process.stdout.write(lines(plan(JSON.parse(fs.readFileSync(arg,'utf8')))))
}else if(mode==='payload' && arg){
  const i=items.findIndex(x=>x.key===arg)
  assert(i>=0,'Unknown issue key')
  process.stdout.write(JSON.stringify(payloads[i],null,2)+'\n')
}else throw Error('Use check, build, payload KEY or plan MAP.json')
