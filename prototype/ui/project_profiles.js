function projectOptions(rows,current){
 return '<option value="">Choose project</option>'+rows
  .filter(({project})=>/^[a-f0-9-]+$/.test(project.id))
  .map(({project})=>'<option value="'+esc(project.id)+'" '+(project.id===current?'selected':'')+'>'+esc(project.name)+'</option>').join('')
}
function projectRow({project:p,head},deleted){
 const title='<span>'+esc(p.name)+'<small>'+esc(p.factoryProfile?.name||p.type)+' · v'+p.version+' · '+esc(head.slice(0,10))+'</small></span>';
 return '<div class="projectActions">'+(deleted?'<div class="item">'+title+'</div>':btn('loadProject:'+p.id,title,'folder','item'))+
 btn((deleted?'restore:':'trash:')+p.id,deleted?'Restore':'Delete')+'</div>'
}
async function moveProject(action,id){
 if(s.pipeline?.busy||s.background||s.saveError)return notify('Finish generation and save your changes first.');
 try{
  const list=await gitCall('list'),trash=action==='trash';
  const {project,head}=(trash?list.projects:list.trash).find(x=>x.project.id===id);
  if(trash&&prompt('Move to local Trash? History will be retained. Type the project name to confirm: '+project.name)!==project.name)return;
  await gitCall(action,{id,human:true,expected:head,name:project.name});
  if(trash&&s.project?.id===id)enterWorkspace(initial());
  else $('pop').close();
  await listProjects();await gitPicker()
 }catch(e){notify(e.message)}
}
function webStagePanel(){
 const review=webReviews.get(s.project.id);
 return section('Web Application · v1','<div class="pad"><p>Stakeholder register approved · Local Ollama</p>'+
 (review?.architecture?' <a class="btn" href="/web-review/'+encodeURIComponent(s.project.id)+'/SYS.3" target="_blank" rel="noopener">Review SYS.3 ↗</a>':'')+
 '<p>Generation stops for your review at each level. Reopen the project after approval to refresh its status.</p>'+
 (!review||review.approved&&!review.architecture?btn('runWeb',review?'Generate SYS.3':'Generate SYS.2','','primary'):'')+
 '<p role="status" id="webState"></p></div>')+gitCard()
}
async function runWeb(){
 const id=s.project.id,box=$('webState');
 try{
  let job=await gitCall('runWeb',{id,expected:s.gitHead});
  while(job.state==='Running'&&box.isConnected){
   box.textContent='Generating locally with Ollama…';
   await new Promise(resolve=>setTimeout(resolve,3000));
   job=await gitCall('webStatus',{id})
  }
  if(!box.isConnected)return;
  if(job.state==='Ready for review')return gitOpen(id);
  box.textContent=job.state
 }catch(e){box.textContent=e.message}
}
