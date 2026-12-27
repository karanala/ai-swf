// Proposal — Read-only consistency check for design fixtures. No runtime gate or assessor.
'use strict'
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const read = name => fs.readFileSync(path.join(__dirname, name), 'utf8')
const json = name => JSON.parse(read(name))
const table = (name, pattern) => read(name).split('\n').filter(line => pattern.test(line))
  .map(line => line.split('|').slice(1,-1).map(cell => cell.trim()))
const profile = json('04-process.json')
const {standard, project, processes, capabilityAttributes} = profile
const cases = json('04-cases.json')
const checkSet = (actual, expected) => assert.deepEqual([...actual].sort(), [...expected].sort())
const say = message => console.log('Fact — ' + message)
const keys = (prefix,n) => Array.from({length:n},(_,i) => prefix+String(i+1).padStart(2,'0'))
assert.equal(profile.offline,true)
assert.equal(project.initialGate,'HOLD')
assert.equal(Object.values(project.requiredBindings).filter(x=>x===null).length,8)
assert.equal(standard.controls.network,'DENY')
assert.equal(standard.controls.independentSelfApproval,'DENY')
assert.equal(standard.limits.repairAttemptsPerIncident,4)
assert.equal(standard.limits.computeLeases,1)

const roles = table('02-agents.md',/^\| [^|]* · [a-z]+\.[a-z]+ \|/).map(r=>r[0].split(' · ')[1])
const skillRows = table('06-evaluation.md',/^\| [a-z]+\.[a-z]+ \|/)
assert.equal(new Set(roles).size,16)
checkSet(skillRows.map(r=>r[0]),roles)
assert(skillRows.every(row=>row.length===4 && row.every(Boolean)))
const shared = table('06-evaluation.md',/^\| S\d+ \|/)
checkSet(shared.map(r=>r[0]),['S1','S2','S3','S4','S5','S6'])
const exercises = table('06-evaluation.md',/^\| E\d+ \|/).map(r=>r[0])
checkSet(exercises,keys('E',14))
const risks = table('06-risk-register.md',/^\| R\d+ · /)
const ids = risks.map(r=>r[0].split(' ')[0])
checkSet(ids,keys('R',19))
const linked = new Set()
for(const r of risks) {
  assert(r.length===5 && r.every(Boolean))
  const refs = r[4].match(/\bE\d+\b/g)
  assert(refs && refs.every(x=>exercises.includes(x)),r[0])
  refs.forEach(x=>linked.add(x))
}
checkSet(linked,exercises)
say(ids.length+' risks linked to '+linked.size+' exercises. '+roles.length+' skills × '+(shared.length+2)+' cases specified. No live qualification.')

const [header,...rows] = read('06-evidence.csv').trimEnd().split(/\r?\n/).map(line=>line.split(','))
// This initial ledger deliberately uses plain fields with no commas or embedded newlines.
const expected = new Map()
for (const p of processes) for(const [a,c] of Object.entries(capabilityAttributes))
  expected.set(p.process+'/PA'+a,[p.process,p.clause,'PA '+a,c,p.checkpoint])
assert.equal(expected.size,80)
checkSet(rows.map(r=>r[1]),expected.keys())
assert.equal(new Set(rows.map(r=>r[8])).size,80)
for(const row of rows) {
  assert.equal(row.length,header.length)
  assert.equal(row[0],'Proposal')
  assert.deepEqual(row.slice(2,7),expected.get(row[1]))
  assert(ids.includes(row[7]) && row[8].endsWith('?'))
  assert.deepEqual(row.slice(9,13),['pilot-engineer','MISSING','UNASSESSED',''])
  assert(row[13])
}
say(rows.length+' unique evidence positions match the profile. All unassessed.')

// Narrow reference oracles for the synthetic Phase 4 examples only.
function metric(x) {
  const rule = standard.metrics.find(m=>m.id===x.id)
  assert(rule)
  if(x.complete===false || x.stale || x.conflicting || x.validated===false) return 'UNKNOWN'
  if(rule.kind==='count') {
    if(!Number.isSafeInteger(x.count) || x.count<0) return 'UNKNOWN'
    return x.count===rule.target?'PASS':'FAIL'
  }
  assert.equal(rule.kind,'ratio')
  assert.equal(rule.target,'all')
  if(!Array.isArray(x.expected)||!x.expected.length||!Array.isArray(x.covered)) return 'UNKNOWN'
  const coverage = new Set(x.covered)
  return x.expected.every(id=>coverage.has(id))?'PASS':'FAIL'
}
function transition(x) {
  const policy = standard.transitionPolicy
  if(x.state==='EVALUATE' && (!Array.isArray(x.results) || !x.results.length ||
    x.results.some(r=>!['PASS','FAIL','UNKNOWN'].includes(r)))) return 'HOLD'
  function matches([key,value]) {
    if(key==='resultsContain') return x.results.includes(value)
    if(key==='allResults') return x.results.every(v=>v===value)
    if(key==='belowRepairLimit') return value===true && Number.isSafeInteger(x.failedRepairs) &&
      x.failedRepairs>=0 && x.failedRepairs<standard.limits.repairAttemptsPerIncident
    return x[key]===value
  }
  return policy.rows.find(r=>r.from===x.state && Object.entries(r.all).every(matches))?.to ?? policy.default
}
checkSet(new Set(cases.metrics.map(x=>x.id)),standard.metrics.map(x=>x.id))
for(const {want,...x} of cases.metrics) assert.equal(metric(x),want,x.id)
for(const {want,...x} of cases.transitions) assert.equal(transition(x),want,x.state)
for(const results of [[],['unrecognized'],['PASS','UNKNOWN']])
  assert.equal(transition({state:'EVALUATE',results}),'HOLD')
for(const failedRepairs of [-1,3.1,4,5,'3'])
  assert.equal(transition({state:'TRIAGE',authorized:true,failedRepairs}),'HOLD')
say(cases.metrics.length+' KPI examples and '+cases.transitions.length+' transition examples matched. Eight extra invalid or blocked cases held.')
say('The draft profile remains on HOLD. No model, product, process or release is approved by this check.')
