// Synthetic document only. --local invokes the loopback model and stops before SYS.1 approval.
const fs=require('node:fs'),assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/../prototype/index.html','utf8');
const js=html.match(/<script>([\s\S]*?)<\/script>/)[1].split('window.matchMedia(')[0];
const live=process.argv.includes('--local');
const sample=['The driver must be able to mute parking alerts.',
 'The display shall show remaining range in kilometres.',
 'The display shall retain the selected language after a restart.',
 'Passenger controls shall support brightness adjustment.',
 'The driver shall be notified when the battery drops below 15 percent.',
 'The driver shall be able to reset the display with one button.',
 'The system shall remember the preferred seat position.',
 'The user shall be able to disable sound.',
 'The pump shall switch off after 90 seconds.',
 'The passenger shall be able to request assistance.'].join('\n');
const source=live?sample:'Fresh water flows into the tank. '.repeat(300)+'Stop at the upper limit.';
const fields={pop:{close(){}},projectName:{value:'Pilot'},projectType:{value:'Item definition'},
 projectText:{value:source},flowItem:{value:source},flowVal:{checked:false},flowReason:{value:'test only'}};
const document={documentElement:{dataset:{ollama:'local'}},getElementById:id=>fields[id],addEventListener(){}};
const memory=new Map(),store={setItem:(k,v)=>memory.set(k,v),getItem:k=>memory.get(k)};
const calls=[];
async function request(path,opts){
 const body=JSON.parse(opts.body);calls.push(body);
 if(live){
  assert.equal(body.mode,'extract');
  const origin='http://127.0.0.1:19552';
  return fetch(origin+path,{...opts,headers:{...opts.headers,Origin:origin}});
 }
 if(body.mode!=='extract')return {ok:true,json:async()=>({model:'fixture',text:'Synthetic '+body.target.id})};
 // Exhaust the automatic repair before testing manual resume and split.
 if(calls.length===2||calls.length===3)return {ok:true,json:async()=>({model:'fixture',rows:{bad:[]}})};
 if(calls.length===4)return {ok:true,json:async()=>({split:true})};
 const rows=Object.fromEntries(body.sources.map(x=>[x.id,x.text.includes('Stop at')?['Flow shall stop.','The tank shall not overflow.']:['The tank shall fill.']]));
 return {ok:true,json:async()=>({rows,model:'fixture',digest:'fixture-pin'})};
}
require('../replay/ui_fixture.cjs')('document','fetch','assert','fields','calls','localStorage','crypto','source','live',js+`
return (async()=>{
 render=()=>projectView();notify=()=>{};navigate=view=>{s.view=view;render()};
 createProject();assert.equal(pipeline().item,source);
 assert(!flowPanel().includes('flowPassage'));
 await flowAction('start');
 const first=pipeline();
 assert.equal(nextStage(),0);assert(!first.approved[0]);
 if(live){
  assert.equal(first.doc.done,first.doc.batches.length,first.error);
  const trace=docExport(first);
  console.log(trace.totalChunks,'chunks',trace.requirements.length,'drafts',trace.segments.map(x=>x.links.length));
  console.log(trace.requirements.at(-1));assert(trace.totalChunks>=2);
  assert(trace.segments.every(x=>x.links.length));return
 }
 assert(source.split(' ').length>1500);
 assert.equal(first.doc.done,1);
 assert.equal(first.doc.tries,2);
 assert(first.error);
 assert.equal(calls.length,3);
 await flowAction('approve');assert(!first.approved[0]);
 loadProject(s.project.id);await docAction('docResume');
 const f=pipeline(),trace=docExport(f);
 assert.equal(trace.completedChunks,trace.totalChunks);
 assert.equal(trace.segments.map(x=>x.text).join(''),source);
 assert.equal(trace.requirements.length,3);
 assert.equal(trace.requirements[0].refs.length,300);
 assert.deepEqual(trace.segments.at(-1).links,['STK-0002','STK-0003']);
 assert.equal(calls.filter(c=>c.sources[0].id==='S0001').length,1);
 assert(calls.every(c=>c.sources.length<=8&&c.mode==='extract'));
 assert(flowPanel().includes('Stakeholder register'));
 s.view='trace';assert(projectView().includes('STK-0003'));
 s.view='flow';await flowAction('approve');
 assert.equal(f.approved[0].register.length,3);
 assert.equal(f.pending.i,1);assert(f.pending.text.includes('STK-0003'));
 assert.equal(calls.filter(c=>c.mode==='generate').length,3);
 const full=source.repeat(12)+'水🌳'.repeat(1500);
 fields.projectText.value=fields.flowItem.value=full;
 fields.projectType.value='Stakeholder requirement';
 createProject();await flowAction('start');loadProject(s.project.id);
 const x=docExport(pipeline());assert.equal(x.segments.map(v=>v.text).join(''),full);
 assert.equal(x.completedChunks,x.totalChunks);
 assert(x.segments.every(v=>full.slice(v.start,v.end)===v.text));
 assert(!pipeline().approved[0]);
 console.log('Whole source, interrupted batch, resume, split, deduplication, reverse links and gates passed');
})()
`)(document,request,assert,fields,calls,store,require('crypto'),source,live).catch(e=>{console.error(e.stack.slice(0,500));process.exitCode=1});
