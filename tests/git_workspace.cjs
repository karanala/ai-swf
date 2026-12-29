// Drive the actual project UI functions against a disposable bare Git repository.
const fs=require('node:fs'),os=require('node:os'),path=require('node:path'),cp=require('node:child_process'),assert=require('node:assert/strict');
const base=path.resolve(__dirname,'..');
const js=fs.readFileSync(path.join(base,'prototype/index.html'),'utf8').match(/<script>([\s\S]*?)<\/script>/)[1].split('window.matchMedia(')[0];
const item='The pump shall remain active when enabled.\n'.repeat(4);
const fields={pop:{close(){}},flowReason:{value:'Synthetic test case'},flowVal:{checked:false},allNeeds:{checked:true},projectError:{},projectName:{value:'Disposable'},projectType:{value:'Item definition'},projectText:{value:item},flowItem:{value:item}};
const document={documentElement:{dataset:{ollama:'local',git:'local'}},getElementById:id=>fields[id],addEventListener(){}};
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'tn-workspace-'));
const driver=`import json,runpy,sys,pathlib
m=runpy.run_path('prototype/local.py')
v=m['Vault'](m['secret'],pathlib.Path(sys.argv[1])/'artifacts.git')
def mock(b):
    if b['mode']=='extract':
        return dict(model='fixture',digest='test',rows={x['id']:['The pump shall stay active.'] for x in b['sources']})
    if b.get('designFormat')=='text':
        return dict(model='fixture',designFormat='text',text='Control receives the input.')
    if b['kind']=='design':
        raise m['FLOW']['DiagramError']('Missing diagram boundary')
    return dict(model='fixture',text='The pump shall activate.')
q=json.load(sys.stdin)
if q['action']=='workflow':
    runner=m['Recovery'](v,'',mock,lambda t:None)
    result=runner.command(q)
    if runner.worker:
        runner.worker.join()
        assert 'held' not in runner.status['state'].lower(), runner.status
elif q['action']=='readPolicyIndex':
    head=v.service(dict(action='load',id=q['id']))['head']
    result=json.loads(v.read(head,'project_policies.json'))
else:
    result=v.service(q)
print(json.dumps(result))`;
async function request(route,opts){
 const b=JSON.parse(opts.body);
 let result;
 if(route==='/artifacts'){
  result=JSON.parse(cp.execFileSync((process.env.TN_PYTHON || 'python3'),['-I','-B','-c',driver,tmp],{cwd:base,input:opts.body,encoding:'utf8'}))
 }else throw Error('Unexpected browser inference request');
 return {ok:true,json:async()=>result}
}
new Function('fields','document','fetch','assert','crypto',js+`
return (async()=>{
 render=()=>projectView();notify=m=>{throw Error(m)};navigate=view=>{s.view=view;render()};
 await createProject();
 assert(s.gitHead);const id=s.project.id;
 await flowAction('start');
 await loadProject(id);assert.equal(nextStage(),0);
 await flowAction('approve');
 await loadProject(id);assert.equal(nextStage(),1);
 assert.equal(pipeline().approved[0].register.length,1);
 assert.equal(pipeline().pending.i,1);
 assert(stageBasis(pipeline(),1));
 assert(gitCard().includes('Revision history'));
 const r=await gitCall('history',{id});
 assert(r.history.length>=4);assert.equal(r.head,s.gitHead);
 await flowAction('approve');assert.equal(nextStage(),11);
 assert(flowPanel().includes('Text fallback'));assert.equal(pipeline().batch.rows[0].diagramAudit.errors.length,5);
 await loadProject(id);assert.equal(pipeline().batch.rows[0].designFormat,'text');
 assert(!pipeline().approved[11]);assert(pipeline().pending);
 await flowAction('approve');await loadProject(id);
 assert.equal(pipeline().approved[11].register[0].designFormat,'text');
 assert.equal(pipeline().approved[11].register[0].diagramAudit.outcome,'text fallback');
 const f=pipeline(),edited='The pump shall activate within one second.';
 fields.unitText={value:edited};fields.unitReason={value:'Document timing'};fields.editError={};fields.saveUnit={};fields.pop.open=true;
 editingUnit={owner:s,i:1,k:0,before:f.approved[1].register[0].text,amend:false};
 await handle('saveUnit');assert.equal(fields.editError.textContent,undefined);
 await loadProject(id);
 const c=pipeline().impact;
 assert(c.rows.some(t=>t.direction==='Downstream'&&t.proposal));
 assert.equal(c.rows.find(t=>t.i===1).proposal.text,edited);
 fields.decisionNote={value:'Synthetic consistency review'};
 for(const t of c.rows)await handle((t.i===1?'acceptChange:':'keepChange:')+t.i);
 notify=m=>assert.match(m,/Reviewed revisions saved/);await handle('applyChanges');await loadProject(id);
 assert.equal(pipeline().approved[1].register[0].text,edited);
 assert(validBatch(pipeline(),2,pipeline().batch,true));assert.equal(nextStage(),2);
 assert(!pipeline().impact);
 for(const kind of ['requirements','design','code','tests']){
  assert(contentBoard(pipeline(),0).includes('tone-'+kind));
  assert(railItems(pipeline()).includes('tone-'+kind));
 }
 const priorHead=s.gitHead,priorDesign=pipeline().approved[11].id,priorSource=pipeline().item;
 assert(projectOptions((await gitCall('list')).projects,id).includes('selected'));
 const info={projects:[{id,stage:'Detailed design',current:'LLD-0002',completed:1,total:2,unit:'drafts',
   state:'Python generation'}],inference:{project:'different-project',status:'Generating',model:'other-model'}};
 info.outputs={[id]:{id:'C-0001',worker:'Coding',model:'fixture',revision:'0123456789abcdef',text:'<script>draft</script>'},
  'different-project':{id:'PRIVATE',text:'Separate project output'}};
 const activity=projectActivity(info,s);
 assert(activity.includes('LLD-0002')&&activity.includes('1 / 2 drafts saved'));
 assert(!activity.includes('other-model'));
 assert(activity.includes('Latest saved output · C-0001')&&activity.includes('&lt;script&gt;'));
 assert(!activity.includes('<script>draft')&&!activity.includes('Separate project output'));
 assert(!activity.includes('<details')&&!activity.includes('activityCard'));
 const other=projectActivity(info,{project:{id:'different-project',name:'Other'}});
 assert(other.includes('Separate project output')&&!other.includes('C-0001'));
 const fallback=projectActivity({}, {project:{id:'held-project',name:'Held'},gitHead:'deadbeef',
  pipeline:{batch:{i:6,rows:[{id:'C-0003',text:'Saved code draft'}]}}});
 assert(fallback.includes('C-0003')&&fallback.includes('Saved code draft')&&fallback.includes('deadbeef'));

 info.inference.project=id;
 assert(projectActivity(info,s).includes('other-model'));
 const currentView=s.view;s.view='flow';
 const flow=projectView();
 assert(flow.indexOf('Live project generation')<flow.indexOf('Human approval gate'));
 assert(flow.indexOf('Human approval gate')<flow.indexOf('Feature synchronization'));
 s.view=currentView;

 assert(projectOptions([{project:{id:'bad markup',name:'Discard'}}],id).includes('Choose project'));
 const originalModal=modal;
 let specMarkup='';
 modal=(_,markup)=>{specMarkup=markup};
 fields.pop.classList={add(){}};
 s.background=true;
 openSpecification();
 assert(specMarkup.includes('Pause and save revision'));
 assert(!specMarkup.includes('readonly'));
 modal=originalModal;
 fields.specificationText={value:'The pump shall stop when disabled.'};
 fields.specificationReason={value:'Synthetic source revision'};
 fields.saveSpecification={disabled:false,isConnected:true};
 fields.specificationStatus={};
 fields.codingPolicyChoice={value:'uber-web-typescript'};
 let specificationClosed=false;
 fields.pop.close=()=>{specificationClosed=true};
 const actualGitCall=gitCall;
 let active=true,paused=false;
 gitCall=async (action,args)=>{
  if(action==='pauseRecovery'){active=false;paused=true;return {}}
  const result=await actualGitCall(action,args);
  if(action==='load'&&active)result.recovery={id};
  return result
 };
 const originalConfirm=globalThis.confirm;globalThis.confirm=()=>true;
 try{await saveSpecification()}finally{gitCall=actualGitCall;globalThis.confirm=originalConfirm}
 assert(specificationClosed);
 assert.equal(s.project.codingPolicy,'uber-web-typescript');
 assert.equal((await gitCall('readPolicyIndex',{id}))[id],'uber-web-typescript');
 assert(paused);assert.equal(fields.specificationStatus.textContent,'Waiting for the current draft to finish and save…');

 await loadProject(id);
 assert.equal(pipeline().item,'The pump shall stop when disabled.');
 assert.equal(pipeline().sourceChange.previousGit,priorHead);
 assert.equal(pipeline().sourceChange.previous['11'].id,priorDesign);
 assert(Object.keys(pipeline().approved).length===0);assert.equal(nextStage(),0);
 assert(flowPanel().includes('Stakeholder register'));
 assert(specificationImpact(pipeline()).includes('Needs revalidation'));
 const historical=await gitCall('load',{id,revision:priorHead});
 assert.equal(historical.saved.pipeline.item,priorSource);
 assert.equal(historical.saved.pipeline.approved['11'],priorDesign);
 await flowAction('approve');await loadProject(id);
 assert.equal(nextStage(),1);assert.equal(pipeline().pending.i,1);
 assert(specificationImpact(pipeline()).includes('Awaiting review'));
 fields.projectProfile={value:'web'};fields.projectText.value='';
 notify=m=>{throw Error(m)};
 await createProject();
 const webId=s.project.id;
 assert.notEqual(webId,id);assert.equal(pipeline().item,'');
 assert.equal(Object.keys(s.project.factoryProfile.agents).length,12);
 await flowAction('start');await loadProject(webId);
 await flowAction('approve');await loadProject(webId);
 assert(pipeline().approved[0]);assert(!pipeline().pending);
 assert(flowPanel().includes('Generate SYS.2'));
 console.log('Fact — Named project restored with exact source, register, links and pending stage from local Git.')
})()`)(fields,document,request,assert,require('node:crypto')).catch(e=>{console.error(e.stack.slice(0,600));process.exitCode=1}).finally(()=>fs.rmSync(tmp,{recursive:true,force:true}));
