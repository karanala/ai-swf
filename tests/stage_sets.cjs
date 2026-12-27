// Isolated synthetic workspaces. --local only probes a writer request, without product approvals.
const fs=require('node:fs'),assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/../prototype/index.html','utf8');
const js=html.match(/<script>([\s\S]*?)<\/script>/)[1].split('window.matchMedia(')[0];
const live=process.argv.includes('--local');
const names=['pumps','windows','vents','lights','seats','wipers','mirrors','valves','sensors','radios','clocks','handles'];
const source=names.map(x=>'The operator shall be able to check the status of the '+x+'.').join('\n');
const fields={pop:{close(){}},projectName:{value:'Fleet'},projectType:{value:'Item definition'},
 projectText:{value:source},flowItem:{value:source},flowVal:{checked:true},flowReason:{value:'Synthetic fixture only'}};
const document={documentElement:{dataset:{ollama:'local'}},getElementById:id=>fields[id],addEventListener(){}};
const memory=new Map(),store={setItem:(k,v)=>memory.set(k,v),getItem:k=>memory.get(k)};
let fail='',calls=[],pauseAt='';
async function request(path,opts){
 const b=JSON.parse(opts.body);
 assert.equal(path,'/assistant');assert.equal(b.workspace,true);
 const ok=data=>({ok:true,json:async()=>data});
 if(live){
  const origin='http://127.0.0.1:19552';
  return fetch(origin+path,{...opts,headers:{...opts.headers,Origin:origin}});
 }
 if(b.mode==='extract')return ok({model:'fixture',digest:'fixture',rows:Object.fromEntries(b.sources.map(x=>[x.id,[x.text.trim()]]))});
 if(b.mode==='ask'){calls.push(b);return ok({model:'notes',text:'Condensed inputs, reviewed separately.'})}
 assert.equal(b.mode,'generate');
 assert(Buffer.byteLength(JSON.stringify(b.sources))<=11500);
 const target=b.target.id;
 assert(b.sources.every(x=>x.id.endsWith(target.slice(-5))||(/^STK-/.test(target)&&/^S[0-9]+$/.test(x.id))));
 calls.push(b);
 if(target===pauseAt){pauseAt='';onPause()}
 if(b.designFormat==='text')return ok({model:'fixture',designFormat:'text',text:'Service processes '+target});
 if(target==='HLD-0002')return {ok:false,json:async()=>({diagramError:true,error:'Missing diagram boundary'})};
 if(target==='HLD-0003'&&!b.diagramRepair)return ok({model:'fixture',text:'invalid syntax'});
 if(target===fail)return {ok:false,json:async()=>({error:'Fixture hold'})};
 let text='The system shall report '+target+'.';
 if(b.kind==='design')text='@startuml\nA -> B : '+target+'\n'+("'abcdef\n".repeat(target==='HLD-0001'?1700:160))+'@enduml';
 if(b.kind==='code'){
  const rid='SWR-'+target.slice(-4);
  assert.equal(b.coding.requirement_id,rid);assert.equal(b.coding.number,Number(target.slice(-4)));
  assert(b.coding.requirement.includes(rid));assert(b.sources.some(x=>x.id.includes('LLD-')));
  return ok({model:'fixture',text:'// @req '+rid+'\nvoid fixture_'+target.slice(-4)+'() {}',requirement_id:rid,
   language:'cpp17',patch:{unified_diff:'+++ b/code/unit/'+target.slice(-4)+'.cpp',deviation_proposals:[]}});
 }
 if(b.kind==='tests')text='Test '+target+' from fixture, execution pending.';
 return ok({model:'fixture',text});
}
let onPause;
require('../replay/ui_fixture.cjs')('document','fetch','assert','fields','calls','localStorage','crypto','source','live','setFail','pause',js+`
return (async()=>{
 renderDiagram=async src=>{if(src==="invalid syntax")throw Error("Syntax error line 2")}; // Synthetic transport fixture.
 render=()=>projectView();notify=()=>{};navigate=view=>{s.view=view;render()};
 if(live){
  const target={id:'SAR-0001',type:stageName(11),title:stageName(11),text:''};
  const result=await (await fetch('/assistant',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({mode:'generate',kind:'design',workspace:true,target,instruction:stageHints[11],
    sources:[{id:'SYS-01@G3/SYS-0001',type:stageName(1),relation:'allocated-to',text:'The controller shall display valve status to the operator.'}]})})).json();
  assert(result.text.startsWith('@startuml')&&result.text.endsWith('@enduml'));
  console.log('Local architecture draft',result.model,result.text.length);return
 }
 createProject();const id=s.project.id;
 await flowAction('start');assert.equal(calls.length,0);
 const total=documentRows(pipeline()).items.length;assert.equal(total,12);
 await flowAction('approve');assert.equal(calls.length,total);assert.equal(nextStage(),1);
 const old=pipeline().approved[0].register[0].text;
 pipeline().approved[0].register[0].text='Stale';await flowAction('approve');assert(!pipeline().approved[1]);
 pipeline().approved[0].register[0].text=old;
 await flowAction('reject');assert.equal(nextStage(),1);assert(!pipeline().pending);
 s.view='agents';assert(nav().includes('Agent Control Center'));
 assert.equal(agentPlan().action,'Start');
 await handle('agent:Start');assert.equal(calls.length,2*total);
 assert.equal(agentPlan().state,'Awaiting approval');
 await handle('agent:Retry');assert.equal(calls.length,2*total);
 assert(projectView().includes('Execution history'));
 const job={kind:'design',mode:'generate',target:'SAR-0001',start:1,model:'fixture',status:'Generating'};
 const monitor=executionPanel({active:job,models:[{name:'fixture',size:1073741824}],writer:'fixture',reviewer:'review',
  observer:'Inactive',history:[{...job,seconds:2,inputs:100,tokens:41,status:'Completed'}]});
 assert(monitor.includes('1 active')&&monitor.includes('SAR-0001')&&monitor.includes('1.00 GiB'));
 assert(monitor.includes('100 / 41')&&monitor.includes('Completed'));
 s.view='flow';
 setFail('SAR-0003');await flowAction('approve');
 assert.equal(pipeline().batch.rows.length,2);
 assert(!pipeline().pending);await flowAction('approve');assert(!pipeline().approved[11]);
 loadProject(id);
 s.view='agents';assert.equal(agentPlan().action,'Retry');
 for(let n=0;n<3;n++)await handle('agent:Retry');
 assert(!agentPlan().action);await handle('agent:Retry');s.view='flow';
 assert.equal(pipeline().batch.tries,4);
 const before=calls.length;await flowAction('generate');assert.equal(calls.length,before);
 await handle('textDesign:one');assert.equal(calls.length,before);
 await handle('reopenSet');assert(flowPanel().includes('Skip diagram'));
 setFail('SAR-0005');await handle('textDesign:one');
 assert.equal(pipeline().batch.rows[2].designFormat,'text');
 assert(pipeline().batch.rows[3].text.startsWith('@startuml'));
 assert(!pipeline().approved[11]);assert(!pipeline().pending);
 await handle('textDesign:rest');setFail('');
 assert(pipeline().batch.rows.slice(4).every(x=>x.designFormat==='text'&&x.links.length));
 assert(!pipeline().approved[11]);
 loadProject(id);assert(flowPanel().includes('Diagram skipped'));
 assert.equal(calls.filter(x=>x.target.id==='SAR-0001').length,1);
 assert.equal(pipeline().batch.rows.length,total);
 const oldState=JSON.parse(JSON.stringify(pipeline()));
 delete oldState.batch;
 delete oldState.approved[1].register;
 delete oldState.history.find(h=>h.id===oldState.approved[1].id).register;
 const legacyId='abc-123';
 localStorage.setItem(projectPrefix+legacyId,JSON.stringify({project:{...s.project,id:legacyId},version:s.project.version,pipeline:oldState,changes:s.changes,req:s.req,event:[]}));
 loadProject(legacyId);assert(pipeline().legacySet);
 assert(flowPanel().includes('Archive downstream'));
 await handle('upgradeSet');loadProject(legacyId);
 assert.equal(nextStage(),1);assert.equal(pipeline().batch.rows.length,total);
 assert(pipeline().history.some(h=>h.cmd==='archived'));
 loadProject(id);
 const invokeStage=submitWorkflow;
 submitWorkflow=args=>invokeStage({...args,observe:'SWR-0002'});
 pause('SWR-0002',()=>{
  s.view='agents';assert.equal(agentPlan().action,'Pause');handle('agent:Pause')
 });
 for(const i of stages().slice(2)){
  loadProject(id);
  const f=pipeline();
  if(i===2){
   assert(!f.pending);assert.equal(f.batch.rows.length,2);
   s.view='agents';assert.equal(agentPlan().action,'Resume');
   assert(projectView().includes('2 / 12'));
   await handle('agent:Resume');assert.equal(calls.filter(c=>c.target.id==='SWR-0001').length,1);
   assert(!agentPlan().action);s.view='flow'
  }
  if(i===4){
   s.background=true;s.view='flow';
   assert(projectView().includes('go:requirements')&&projectView().includes('go:design'));
   await handle('go:requirements');assert(projectView().includes('Stakeholder register'));
   await handle('art:2');assert(projectView().includes('SWR-0001'));
   await handle('go:design');await handle('art:3');
   assert(projectView().includes('HLD-0001')&&projectView().includes('Read-only · Live'));
   assert(!projectView().includes('flow:approve'));
   await handle('art:4');assert(projectView().includes(f.batch.rows[0].id));
   await flowAction('approve');assert(!f.approved[4]);assert.equal(saveProject(),false);
   const original=s;
   s={...s,gitHead:'old',branch:3,selected:4,view:'design',hideDiagram:true,chatDraft:'keep',pipeline:structuredClone(f)};
   s.pipeline.pending=null;
   s.pipeline.batch.rows.length=3;
   assert(projectView().includes('Queued for STK-0004'));
   assert.equal(liveProgress(s).count,3);
   const snapshot=()=>({head:'latest',saved:JSON.parse(localStorage.getItem(projectPrefix+id)),recovery:{id}});
   assert(!acceptCheckpoint(s,'stale',s.project.version,snapshot()));
   assert(acceptCheckpoint(s,'old',s.project.version,snapshot()));
   assert.equal(liveProgress(s).count,total);
   assert.equal(liveProgress(s).status,'Review ready');
   assert.deepEqual([s.view,s.selected,s.branch,s.hideDiagram,s.chatDraft],['design',4,3,true,'keep']);
   assert(projectView().includes('ICD-0004'));
   assert(acceptCheckpoint(s,'latest',s.project.version,{...snapshot(),recovery:{}}));
   assert(!s.background);assert.equal(s.view,'design');assert.equal(s.branch,3);
   s=original;
   await handle('go:flow');assert(projectView().includes('pauseRecovery'));
   s.background=false;
  }
  if(i===6){assert(flowPanel().includes('Unified diff'));assert.equal(f.batch.rows[0].language,'cpp17')}
  if(i===7)assert(f.approved[6].register[0].patch.unified_diff.includes('0001.cpp'));
  if(i===3){
   const group=calls.filter(x=>x.target.id==='HLD-0002');
   assert.deepEqual(group.map(x=>x.diagramRepair?.number||0),[0,1,2,3,4,0]);
   assert.equal(group[5].designFormat,'text');assert(!f.approved[i]);
   assert.equal(f.batch.rows[1].diagramAudit.outcome,'text fallback');
   assert.equal(f.batch.rows[2].diagramAudit.errors.length,1);
   assert.equal(f.batch.rows[3].diagramAudit.errors.length,0);
   const repair=calls.find(x=>x.target.id==='HLD-0003'&&x.diagramRepair);
   assert.equal(repair.diagramRepair.previous,'invalid syntax');
   assert.equal(repair.diagramRepair.diagnostic,'Syntax error line 2');
   assert.equal(flowPanel().includes('Text fallback'),true);
  }
  assert.equal(nextStage(),i);
  assert.equal(f.pending?.i,i,f.error||'No draft at '+i);
  assert.equal(f.batch.rows.length,total);
  assert(flowPanel().includes('Approve'));
  s.selected=i;s.view=artView(i);s.branch=1;
  assert(projectView().includes(itemKey(i,'STK-0002')));
  s.view='flow';await flowAction('approve');
  assert.equal(f.approved[i]?.register.length,total);
 }
 loadProject(id);assert.equal(nextStage(),null);
 const f=pipeline(),graph=stageTrace(f);
 assert.equal(graph.rows.length,total*15);
 const oldSelection=[s.view,s.selected,s.branch];
 assert(!projectView().includes('branchPicker'));
 assert(nav().includes('kbuildbot')&&bar().includes('ask kbot'));
 for(let k=0;k<total;k++){
  const g=branchGraph(f,k);
  assert.equal(g.nodes.length,15);
  assert(g.nodes.every(n=>n.status==='Approved'&&n.id.endsWith(String(k+1).padStart(4,'0'))));
  assert.equal(g.links.length,stages().reduce((sum,i)=>sum+inputs(i).length,0));
  for(const l of g.links)assert(inputs(l.to).some(([i,,rel])=>i===l.from&&rel===l.relation))
 }
 await handle('branch:6,2');assert.equal(s.view,'code');
 const map=mapView(f,2);
 assert(map.includes('LLD-0003 · satisfies')&&map.includes('UT-0003 · verified-by'));
 assert(branchMermaid(f,2).includes('A6 -->|verified-by| A7'));
 assert(!map.includes('NaN'));
 await handle('allBranches');
 assert.equal((mapView(f,2).match(/class="kbChip /g)||[]).length,15*total);
 await handle('branch:7,2');assert(!s.kbAll);assert.equal(s.view,'tests');assert.equal(s.branch,2);
 s.artSearch='stk-0003';assert(railItems(f).includes('STK-0003')&&!railItems(f).includes('STK-0002'));s.artSearch='';
 [s.view,s.selected,s.branch]=oldSelection;
 assert.equal(graph.lookup.size,graph.rows.length);
 for(const row of graph.rows){
  if(!row.i)continue;
  assert.equal(row.links.length,inputs(row.i).length);
  for(const link of row.links){
   const parent=graph.lookup.get(link.id);
   assert.equal(parent.stake,row.stake);
   assert(parent.usedBy.some(x=>x.id===row.key&&x.relation===link.relation));
  }
 }
 assert(calls.some(x=>x.mode==='ask'));
 assert(f.approved[5].register[0].notes.length>1);
 assert(flowPanel().includes('Execution')||flowPanel().includes('execution'));
 assert(traceSet(f).includes('VAL-0001'));
 let exported;
 downloadText=(name,body)=>{exported=JSON.parse(body)};
 handle('cycleExport');
 assert.equal(exported.artifacts.length,total*15);
 assert.equal(exported.requirements.length,total);
 assert.equal(exported.execution,'No execution evidence');
 handle('branch:11,2');assert.equal(s.branch,2);assert(projectView().includes('SAR-0003'));
 s.selected=2;s.branch=3;s.view='requirements';
 const html=contentBoard(f,3),path=reach(branchGraph(f,3).links,2);
 assert(html.includes('data-uml')&&html.includes('fixture_0004')&&html.includes('Test UT-0004'));
 assert(html.includes('SWR-0004')&&!html.includes('fixture_0003'));
 assert.equal(path.dir(0),'Upstream');assert.equal(path.dir(7),'Downstream');
 const prior=f.approved[2],other=prior.register[0].text;
 const updated='The system shall report SWR-0004 within 20 ms.';
 await submitWorkflow({cmd:'edit',i:2,k:3,before:prior.register[3].text,text:updated,reason:'Timing revision'});
 assert.equal(f.resume,false);
 await assert.rejects(submitWorkflow({cmd:'applyChanges'}),/Review every/);
 assert(f.impact.rows.some(t=>t.direction==='Upstream'&&t.proposal));
 assert(f.impact.rows.some(t=>t.direction==='Downstream'&&t.proposal));
 assert.deepEqual(f.approved[2],prior);
 for(const t of f.impact.rows){
  t.choice=t.i===2?'accept':'keep';t.note='Synthetic decision'
 }
 await submitWorkflow({cmd:'applyChanges'});
 assert.equal(f.approved[2].register[3].text,updated);
 assert.equal(f.approved[2].supersedes,prior.id);
 assert.notEqual(prior.register[3].text,updated);
 assert.equal(f.approved[2].register[0].text,other);
 assert.equal(nextStage(),null);
 assert.equal(branchGraph(f,3).links.length,stages().reduce((n,i)=>n+inputs(i).length,0));
 assert(await saveProject());loadProject(id);
 assert.equal(nextStage(),null);assert.equal(pipeline().approved[2].register[3].text,updated);
 const g2=pipeline();
 await submitWorkflow({cmd:'edit',i:0,k:3,before:g2.approved[0].register[3].text,text:'Updated stakeholder intent.',reason:'Source review'});
 for(const t of g2.impact.rows){t.choice=t.i?'keep':'accept';t.note='Review'}
 await submitWorkflow({cmd:'applyChanges'});assert.equal(documentRows(g2).items[3].text,'Updated stakeholder intent.');
 assert.equal(nextStage(),null);
 s.view='flow';
 await flowAction('restart');assert.equal(nextStage(),-1);assert.equal(stageTrace(g2).rows.length,0);
 console.log('Passed 12 stakeholders × 15 stages, complete links, rejection, recovery, size and stale gates');
})()
`)(document,request,assert,fields,calls,store,require('crypto'),source,live,value=>fail=value,(id,cb)=>{pauseAt=id;onPause=cb}).catch(e=>{console.error(e.stack.slice(0,720));process.exitCode=1});
