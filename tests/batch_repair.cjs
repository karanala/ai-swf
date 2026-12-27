const fs=require('node:fs'),assert=require('node:assert/strict');
const js=fs.readFileSync(__dirname+'/../prototype/index.html','utf8').match(/<script>([\s\S]*?)<\/script>/)[1].split('window.matchMedia(')[0];
const source='The pump must stay on.\n'.repeat(72);
const fields={pop:{close(){}},projectName:{value:'Pilot'},projectType:{value:'Item definition'},
 projectText:{value:source},flowItem:{value:source},flowVal:{checked:false},flowReason:{value:'Synthetic'}};
const document={documentElement:{dataset:{ollama:'local'}},getElementById:id=>fields[id],addEventListener(){}};
const memory=new Map(),store={setItem:(k,v)=>memory.set(k,v),getItem:k=>memory.get(k)},calls=[];
async function request(path,options){
 const b=JSON.parse(options.body);calls.push(b);
 if(calls.length>=2&&calls.length<=5)return {ok:false,json:async()=>({repair:true,error:'S0009 · Draft 1 · Missing shall'})};
 return {ok:true,json:async()=>({model:'fixture',digest:'pin',rows:Object.fromEntries(b.sources.map(x=>[x.id,['The pump shall stay on.']]))})}
}
require('../replay/ui_fixture.cjs')('document','fetch','assert','fields','calls','localStorage','crypto',js+`
return (async()=>{
 render=()=>projectView();notify=()=>{};navigate=view=>{s.view=view;render()};
 createProject();await flowAction('start');
 assert.equal(calls.length,3);assert.equal(calls[2].feedback,'S0009 · Draft 1 · Missing shall');
 assert(flowPanel().includes('Comments for local Ollama'));
 loadProject(s.project.id);const f=pipeline();
 assert.equal(f.doc.done,1);
 fields.docComment={value:'Keep pump condition'};
 await docAction('docResume');await docAction('docResume');
 assert.equal(f.doc.tries,4);assert.equal(calls.length,5);
 fields.docComment.value='';await docAction('docResume');assert.equal(calls.length,5);
 fields.docComment.value='Preserve the exact condition';await docAction('docResume');
 assert.equal(calls[5].comment,fields.docComment.value);assert.equal(calls[6].comment,'');
 assert.equal(calls.filter(x=>x.sources[0].id==='S0001').length,1);
 assert.equal(docExport(f).repairs.at(-1).comment,fields.docComment.value);
 assert.equal(f.doc.done,f.doc.batches.length);assert.equal(nextStage(),0);
 console.log('Batch feedback, retry hold, comment scope and saved progress passed')
})()`)(document,request,assert,fields,calls,store,require('crypto')).catch(e=>{console.error(e.stack.slice(0,500));process.exitCode=1});
