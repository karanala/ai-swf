const fs=require('node:fs'),assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/index.html','utf8');
const js=html.match(/<script>([\s\S]*?)<\/script>/)[1].split('window.matchMedia(')[0];
const fields={pop:{close(){}},flowReason:{value:'isolated check'},flowVal:{checked:false},projectError:{},projectName:{value:'Greenhouse'},projectType:{value:'Stakeholder requirement'},projectText:{value:'The greenhouse shall alert the operator when the temperature exceeds 35 degrees Celsius.'}};
const document={documentElement:{dataset:{ollama:'local'}},getElementById:id=>fields[id],addEventListener(){},querySelector(){return {innerText:'Greenhouse temperature control'}}};
const memory=new Map(),store={setItem:(k,v)=>memory.set(k,v),getItem:k=>memory.get(k)};
const live=process.argv.includes('--local');
let calls=[];
async function request(path,opts){
 const body=JSON.parse(opts.body);calls.push(body);
 assert(body.workspace);assert(body.target.id);
 if(live){
  const origin='http://127.0.0.1:19552';
  return fetch(origin+path,{...opts,headers:{...opts.headers,Origin:origin}});
 }
 if(body.kind==='code'&&body.mode==='generate'){
  assert.equal(body.coding.requirement_id,'SWR-01');
  return {ok:true,json:async()=>({text:'// @req SWR-01\nvoid sample() {}',model:'fixture',language:'cpp17',
    requirement_id:'SWR-01',patch:{unified_diff:'+++ b/code/unit/0001.cpp',deviation_proposals:[]}})}
 }
 if(body.designFormat==='text')return {ok:true,json:async()=>({model:'fixture',designFormat:'text',text:'Sensor reports readings to the controller.'})};
 if(body.target.id==='HLD-01'&&body.kind==='design'&&!body.diagramRepair)return {ok:false,json:async()=>({diagramError:true,error:'Invalid diagram'})};
 if(body.kind==='design'&&body.target.id==='SAR-01')return {ok:false,json:async()=>({error:'Diagram unavailable'})};
 return {ok:true,json:async()=>({text:'Draft '+calls.length,model:'fixture'})};
}
require('../replay/ui_fixture.cjs')('document','fetch','assert','fields','live','calls','localStorage','crypto',js+`
return (async()=>{
 renderDiagram=async()=>({}); // Synthetic transport fixture.
 render=()=>projectView();notify=()=>{};navigate=view=>{s.view=view;render()};
 fields.importStatus={};fields.projectText.isConnected=true;
 const input=fields.projectText.value;fields.projectText.value='';
 await readProject({size:input.length,arrayBuffer:async()=>Buffer.from(input)});
 assert.equal(fields.projectText.value,input);
 const large=input.repeat(7000);
 assert(large.length>512000);
 await readProject({size:large.length,arrayBuffer:async()=>Buffer.from(large)});
 assert.equal(fields.projectText.value,large);
 await readProject({size:3,arrayBuffer:async()=>Buffer.from([65,0,66])});
 assert.match(fields.projectError.textContent,/binary/);
 assert.equal(fields.projectText.value,large);
 await readProject({size:input.length,arrayBuffer:async()=>Buffer.from(input)});
 createProject();const id=s.project.id;
 assert(flowPanel().includes('Approve SYS.1 & generate SYS.2'));
 fields.flowItem=fields.projectText;
 await flowAction('start');
 assert(s.pipeline.pending,s.pipeline.error);
 assert.equal(s.pipeline.pending.i,1);assert.equal(calls[0].sources.length,1);
 loadProject(id);assert.equal(nextStage(),1);assert(s.pipeline.pending);
 s.thread=[];fields.chatText={value:'What is the temperature threshold?'};
 showChat=()=>{};await askChat();
 assert.match(s.thread[1].by,live?/qwen3\.5:4b|gemma4:12b/:/fixture/);
 console.log('SYS.2 proposal and contextual chat',s.pipeline.pending.model,s.thread[1].by);
 if(live)return;
 for(const i of stages().slice(1)){
  assert.equal(nextStage(),i);
  if(i===3){assert.equal(pipeline().pending.diagramAudit.errors.length,1);assert(!pipeline().approved[3])}
  if(i===11){
   assert(!pipeline().pending);assert(flowPanel().includes('Skip diagram'));
   await handle('textDesign:one');loadProject(id);
   assert.equal(pipeline().pending.designFormat,'text');assert(!pipeline().approved[11])
  }
  await flowAction('approve');
  s.view=artView(i);s.selected=i;
  assert(projectView().includes(artifact(i)[0]));
  if(i===6)assert(projectView().includes('Unified diff'));
  if(i===11)assert(projectView().includes('Diagram skipped'));
  s.view='flow'
 }
 assert.equal(nextStage(),null);
 fields.projectName.value='Second';fields.projectType.value='Item definition';createProject();
 assert.equal(nextStage(),-1);assert(!s.thread);assert.equal(currentText(0),'');
 await flowAction('start');assert.equal(nextStage(),0);
 loadProject(id);assert.equal(nextStage(),null);assert.equal(s.project.name,'Greenhouse');
 console.log('Passed both intake paths, project separation, restore and decomposition');
})()
`)(document,request,assert,fields,live,calls,store,require('crypto')).catch(e=>{console.error(e.stack.slice(0,550));process.exitCode=1});
