// Fact — Exercise the shipped browser logic with synthetic input, storage and model responses.
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const assert=require('node:assert/strict');
const page=fs.readFileSync(path.join(__dirname,'../prototype/index.html'),'utf8');
const js=page.match(/<script>([\s\S]*?)<\/script>/)[1].split('window.matchMedia(')[0];
const sha=value=>crypto.createHash('sha256').update(JSON.stringify(value)).digest('hex');
const item='The greenhouse shall alert the operator when the temperature exceeds 35 degrees Celsius.';
const fields={pop:{close(){}},flowReason:{value:'Synthetic gate only'},flowVal:{checked:true},
 projectError:{},projectName:{value:'Greenhouse'},projectType:{},projectText:{value:item},flowItem:{value:item}};
const document={documentElement:{dataset:{ollama:'local'}},getElementById:id=>fields[id],addEventListener(){}};
const memory=new Map(),store={setItem:(k,v)=>memory.set(k,v),getItem:k=>memory.get(k)};
const trail={label:'Fact',scope:'Synthetic workflow only. No human approvals or model evidence.',item,paths:[]};
let active;
async function request(route,options){
 assert.equal(route,'/assistant');assert.equal(options.method,'POST');
 const b=JSON.parse(options.body);
 assert(b.workspace && b.mode==='generate' && b.target.text==='');
 assert(b.sources.length>0);
 active.calls.push({target:b.target.id,level:b.target.type,from:b.sources.map(x=>x.id),requestSha256:sha(b)});
 const row={model:'fixture',text:'Synthetic '+b.target.id};
 if(b.kind==='code'){
  assert.equal(b.coding.requirement_id,'SWR-01');
  assert.equal(b.coding.requirement,'Synthetic SWR-01');
  assert.equal(b.coding.number,1);
  Object.assign(row,{language:'cpp17',requirement_id:'SWR-01',patch:{unified_diff:'+++ b/code/unit/0001.cpp',deviation_proposals:[]}});
 }
 return {ok:true,json:async()=>row};
}
const exercise=require('../replay/ui_fixture.cjs')('document','fetch','assert','fields','localStorage','crypto','test',js+`
return (async()=>{
 renderDiagram=async()=>({}); // Synthetic transport fixture.
 render=()=>projectView();notify=()=>{};navigate=view=>{s.view=view;render()};
 createProject(); const id=s.project.id;
 await flowAction('start');
 for(const i of stages().slice(test.skip)){
  loadProject(id);
  assert.equal(nextStage(),i);
  assert.equal(pipeline().pending.i,i);
  assert.equal(test.calls.at(-1).target,artifact(i)[0]);
  await flowAction('approve');
 }
 loadProject(id);
 assert.equal(nextStage(),null);
 const f=pipeline();
 for(const i of stages()){
  const a=f.approved[i];
  assert.deepEqual(a.parents,inputs(i).map(([j])=>f.approved[j].id));
  test.links.push([a.id,a.parents,stages().filter(j=>f.approved[j].parents.includes(a.id)).map(j=>f.approved[j].id)]);
 }
 assert.equal(test.calls.length,stages().length-test.skip);
 assert.equal(f.history.length,test.calls.length+1);
})()`);
(async()=>{
 for(const [start,skip] of [['Item definition',0],['Stakeholder requirement',1]]){
  fields.projectType.value=start;
  active={start,skip,calls:[],links:[]};trail.paths.push(active);
  await exercise(document,request,assert,fields,store,crypto,active);
 }
 if(process.argv[2]==='--print')return process.stdout.write(JSON.stringify(trail,null,2)+'\n');
 assert.deepEqual(trail,JSON.parse(fs.readFileSync(path.join(__dirname,'expected.json'),'utf8')));
 console.log('Fact — Both paths match recorded requests, restored gates and reverse links.');
})().catch(e=>{console.error(e.message.slice(0,400));process.exitCode=1});
