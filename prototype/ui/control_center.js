let agentStats=null,agentPolling=false,agentError='',agentTime='',pauseRequested='';
function agentPlan(){
 if(!s.project)return {state:'Select a project'};
 const f=s.pipeline,m=liveProgress(s),i=nextStage(),w=m.extract?f.doc:f.batch;
 const tries=Math.max(w?.tries||0,f.attempts||0);
 const task=f.impact?'Change review · '+f.impact.id:i===-1?'Source review':i===null?'V-cycle complete':stageName(i);
 const detail=f.impact?f.impact.rows.find(t=>!t.choice&&!t.manual&&!t.proposal&&t.tries<4)?.id:m.extract?'Chunk '+Math.min(m.count+1,m.total):f.batch&&m.count<m.total?itemKey(i,f.approved[0].register[m.count].id):m.last;
 const plan={...m,task,detail,tries,state:m.status};
 if(!f.root){plan.total=0;plan.detail=''}
 if(s.saveError||f.legacySet)return {...plan,state:'Review required'};
 if(f.busy||s.background){
  const canPause=s.background||w||f.impact;
  const pausing=s.background?pauseRequested===s.project.id:w?.pause||f.impact?.pause;
  return {...plan,state:pausing?'Pausing after current task':m.status,action:canPause&&!pausing?'Pause':null}
 }
 if(f.impact){
  const queue=f.impact.rows.filter(t=>!t.manual&&!t.choice&&!t.proposal&&t.tries<4);
  return {...plan,action:queue.length?(queue.some(t=>t.error)?'Retry':'Resume'):null}
 }
 if(i===-1)return {...plan,state:'Source approval required',action:'Start'};
 if(f.pending||i===null||m.extract&&m.count===m.total)return {...plan,state:i===null?'Stages approved':'Awaiting approval'};
 if(tries>=4)return {...plan,state:'Four attempts · Engineer review'};
 return {...plan,action:f.error&&!f.error.startsWith('Rejected · ')?'Retry':w?.pause||m.count||f.resume?'Resume':'Start'}
}
function projectControls(){
 const p=agentPlan();
 if(!s.project)return section('Project queue','<div class="pad stack">Choose a project to control its next eligible stage.<div id="projectList"></div></div>');
 const controls=['Start','Pause','Resume','Retry'].map(key=>btn('agent:'+key,key,'',key===p.action?'primary':'btn',p.action===key?'':'disabled')).join('');
 const problem=s.saveError||s.pipeline.error;
 const worker=p.i==null?'':assistantRoles[artView(p.i)];
 return section(esc(s.project.name),'<div class="pad stack">'+(worker?'<small>'+esc(worker)+'</small>':'')+'<div class="between"><strong>'+esc(p.task)+'</strong>'+tag(esc(p.state),problem?'warn':'good')+'</div>'+
 (p.total?'<progress aria-label="Task completion" max="'+p.total+'" value="'+p.count+'"></progress><small>'+p.count+' / '+p.total+(p.extract?' chunks':' items')+' · '+Math.floor(100*p.count/p.total)+'%'+(p.detail?' · '+esc(p.detail):'')+(p.tries?' · Attempt '+p.tries+' / 4':'')+'</small>':'')+
 (problem?note(esc(problem),'warn'):'')+'<div class="row">'+controls+'</div><small>Pause finishes the current chunk or draft. Single requests finish at the review gate. Every approval stays manual.</small></div>',btn('go:flow','Review gate','gate'))
}
async function agentCommand(key){
 if(!s.project||s.view!=='agents'||agentPlan().action!==key)return;
 const f=s.pipeline;
 if(key==='Start'&&nextStage()===-1)return navigate('flow');
 if(key==='Pause'){
  try{await gitCall('pauseRecovery',{id:s.project.id});pauseRequested=s.project.id}catch(e){notify(e.message)}
  drawAgents();return
 }
 if(gitSaving||s.saveError||agentStats?.active)return notify('Wait for the current local operation to finish.');
 if(f.impact)return proposeChanges();
 if(f.doc&&!f.approved[0])return docAction('docResume',0);
 return generateStage(f.resumeFormat||'')
}
function jobRole(job){
 if(!job)return '';
 return ({review:'Reviewer',ask:'ask kbot / context',validateCode:'Clang validation',extract:'Requirements author'})[job.mode]||assistantRoles[job.kind]||'Local assistant'
}
function executionPanel(stats){
 const active=stats?.active,role=jobRole(active);
 const roles=[...Object.values(assistantRoles),'Reviewer','ask kbot / context','Clang validation'];
 const cards=roles.map(name=>{
  const current=role===name;
  const last=stats?.history.find(j=>jobRole(j)===name);
  return '<div class="agentRole'+(current?' on':'')+'"><strong>'+esc(name)+'</strong><br>'+
  tag(!stats?'Unknown':current?esc(active.status):'Idle',current?'good':'')+
  '<small>'+esc(current?[active.mode,active.target,active.model,active.context?active.context+' context':'',Math.max(0,Math.floor(Date.now()/1000-active.start))+'s'].filter(Boolean).join(' · '):last?'Last · '+last.status:'')+'</small></div>'
 }).join('');
 const usage=stats?stats.models.map(row=>[row.name,row.size? (row.size/1073741824).toFixed(2)+' GiB':'',row.context?row.context+' context':''].filter(Boolean).join(' · ')).join(' / ')||(stats.reachable?'No model loaded':'Ollama unavailable'):'Waiting for local service';
 return section('Local workers','<div class="agentGrid">'+cards+'</div><div class="pad stack"><b>'+esc(usage)+'</b>'+
 (stats?'<small>Writer · '+esc(stats.writer)+'　 Reviewer · '+esc(stats.reviewer)+'</small><small>Recovery · '+esc(stats.recovery||'Idle')+'　 Git observer · '+esc(stats.observer)+'</small>':'')+
 (agentError?note(esc(agentError),'warn'):'')+'</div>',tag(stats?(active?'1 active':'0 active'):'Connecting'))+
 section('Execution history',stats?.history.length?data(['Time','Worker','Task','Model','In / out tokens','Duration','Result'],stats.history.map(j=>[
  new Date(j.start*1000).toLocaleTimeString(),esc(jobRole(j)),esc(j.mode+' '+j.target),esc(j.model||'—'),(j.inputs??'—')+' / '+(j.tokens??'—'),j.seconds+'s',esc(j.status)
 ])):'<p class="pad">No recorded requests in this service session.</p>','<small>Last 50 requests · All local projects</small>')
}
function agentPage(){
 return heading('Agent Control Center','Local runtime · One inference at a time',btn('projects','Switch project','folder'))+
 '<div class="stack agentCenter"><div id="agentProject">'+projectControls()+'</div><small id="agentTime" role="status">'+esc(agentTime)+'</small><div id="agentJobs" class="stack">'+executionPanel(agentStats)+'</div>'+
 (s.project?section('Project activity','<div id="agentEvents">'+projectEvents()+'</div>',btn('go:log','Decisions')):'')+syncCard()+'</div>'
}
function projectEvents(){
 return data(['Actor','Saved activity'],s.event.slice(0,40).map(([a,b])=>[esc(a),esc(b)]))
}
function drawAgents(){
 if(s.view!=='agents'||!$('agentJobs'))return;
 const replace=(id,html)=>{
  const el=$(id);if(!el||el.dataset.last===html)return;
  const left=el.querySelector('.scroll')?.scrollLeft;
  el.innerHTML=html;el.dataset.last=html;
  if(left&&el.querySelector('.scroll'))el.querySelector('.scroll').scrollLeft=left
 };
 if(s.project){replace('agentProject',projectControls());replace('agentEvents',projectEvents())}
 replace('agentJobs',executionPanel(agentStats));
 $('agentTime').textContent=agentTime
}
async function pollAgents(){
 if(s.view!=='agents'||agentPolling)return;
 agentPolling=true;
 try{
  const session=document.documentElement.dataset.session;
  if(!session)throw Error();
  const res=await fetch('/agents',{credentials:'omit',mode:'same-origin',redirect:'error',cache:'no-store',headers:{'X-TN-Session':session},signal:AbortSignal.timeout(5000)});
  if(res.status===403)await renewGitSession(session);
  if(!res.ok)throw Error();
  agentStats=await res.json();agentTime='Updated '+new Date().toLocaleTimeString()+' · Refreshes every 3 seconds';agentError=''
 }catch{
  agentStats=null;agentTime='Telemetry disconnected';agentError='Local monitor unavailable. Check the workspace service.'
 }finally{agentPolling=false;drawAgents()}
}
