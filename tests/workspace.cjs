const assert=require('node:assert/strict');
const html=require('node:fs').readFileSync(__dirname+'/../prototype/index.html','utf8');
const js=html.match(/<script>([\s\S]*?)<\/script>/)[1].split('window.matchMedia(')[0];
const fields={projectList:{},projectName:{value:'Isolation'},projectType:{value:'Item definition'},
 projectText:{value:''},projectError:{},pop:{close(){}}};
const document={documentElement:{dataset:{}},getElementById:k=>fields[k],addEventListener(){}};
const storage={setItem(k,v){this[k]=v},getItem(k){return this[k]}};
new Function('document','localStorage','assert','fields','crypto',js+`
return (async()=>{
 assert.equal(s.project,undefined);
 assert.equal(defaultItem,'');
 assert.match(workspace(),/AI software factory/);
 await listProjects();
 assert.match(fields.projectList.innerHTML,/No projects yet/);
 assert(!nav().includes('go:code'));
 await createProject();
 assert(!s.project && fields.projectError.textContent);
 navigate=view=>{s.view=view};
 fields.projectText.value='The editor shall export UTF-8 text.';
 await createProject();
 assert.equal(s.pipeline.item,fields.projectText.value);
 assert.deepEqual(s.pipeline.approved,{});
 assert.equal(nextStage(),-1);
 assert(sequence.every(i=>currentText(i)===''));
 for(const view of ['requirements','design','code','tests','trace','log','flow']){
   s.view=view;
   assert(projectView().includes(screens[view])||view==='log');
 }
 await listProjects();
 assert.equal(fields.projectList.innerHTML.match(/loadProject:/g).length,1);
 assert(fields.projectList.innerHTML.includes('Isolation'));
 console.log('Fact — Empty workspace, rejected blank source, isolated intake and project views passed.');
})()`)(document,storage,assert,fields,require('node:crypto')).catch(e=>{console.error(e);process.exitCode=1});
