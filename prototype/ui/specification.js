function specificationImpact(f){
 const change=f.sourceChange;
 if(!change)return '';
 const rows=Object.entries(change.previous).map(([key,prior])=>{
  const i=Number(key),current=f.approved[i],draft=f.pending?.i===i?f.pending:null;
  const old=f.history.find(record=>record.id===prior.id);
  let result='Needs revalidation';
  if(current||draft){
   const before=old?.register?.map(x=>x.text)||[old?.text];
   const after=current?.register?.map(x=>x.text)||(draft&&f.batch?.i===i?f.batch.rows.map(x=>x.text):[(current||draft).text]);
   const counts=new Map();
   for(const text of before)counts.set(text,(counts.get(text)||0)+1);
   let equal=0;
   for(const text of after)if(counts.get(text)>0){equal++;counts.set(text,counts.get(text)-1)}
   result=(current?'Approved for revised source':'Awaiting review')+' · '+equal+' exact matches, '+(after.length-equal)+' new or changed, '+(before.length-equal)+' previous without a match';
  }
  return [esc(stageName(i)),snapshotLink(prior.id),esc(prior.count),esc(result)]
 });
 return '<details><summary>Source change · Downstream revalidation</summary><p>'+esc(change.reason)+'</p>'+
  (change.previousRoot?'<p>Previous source '+snapshotLink(change.previousRoot)+'</p>':'')+
  '<small>Previous Git revision '+esc(change.previousGit||'')+' · Text matches do not establish consistency or equivalence.</small>'+
  (rows.length?data(['Stage','Previous approval','Artifacts','Current review'],rows):'<p>No previous stage approvals.</p>')+
  '</details>'
}
let specificationEdit=null;
function openSpecification(){
 if(!s.project)return;
 const f=pipeline(),source=f.fullSource||f.item||'';
 const editable=gitEnabled&&!f.impact&&!gitSaving;
 specificationEdit={owner:s,root:f.root,source};
 modal('Input specification · '+esc(s.project.name),
  '<p>'+esc(s.project.origin||'Reviewed text')+' · '+esc(f.root||'Draft source')+'</p>'+
  '<label class="form">Source text<textarea id="specificationText" class="specificationEditor" spellcheck="false" rows="18" '+(editable?'':'readonly')+'>'+esc(source)+'</textarea></label>'+
  (editable?'<label class="form">Change rationale<textarea id="specificationReason" rows="2" maxlength="800"></textarea></label>'+
   '<small>Saving starts a new source revision. Previous approvals stay in Git history. Requirements, design, code and tests return through their review gates.</small>'+
   '<p id="specificationStatus" role="status"></p>'+btn('saveSpecification',s.background?'Pause and save revision':'Save revision and start revalidation','','primary','id="saveSpecification"'):
   '<small>Finish the open review or open the local workspace before editing.</small>')+specificationImpact(f));
 $('pop').classList.add('wide');
}
async function saveSpecification(){
 const {owner,root,source}=specificationEdit;
 const item=$('specificationText').value,why=$('specificationReason').value.trim();
 const button=$('saveSpecification'),status=$('specificationStatus');
 if(button.disabled)return;
 if(!item.trim()||!why)return notify('Enter a source specification and change rationale.');
 if(item.trim()===source.trim())return notify('The specification is unchanged.');
 if(!confirm('Save a new source revision and send previous artifacts through review again?'))return;
 button.disabled=true;
 try{
  const id=owner.project.id;
  let loaded=await gitCall('load',{id});
  if(loaded.recovery?.id===id){
   try{await gitCall('pauseRecovery',{id})}
   catch(e){
    loaded=await gitCall('load',{id});
    if(loaded.recovery?.id===id)throw e
   }
   status.textContent='Waiting for the current draft to finish and save…';
   for(let n=0;n<120&&loaded.recovery?.id===id;n++){
    await new Promise(resolve=>setTimeout(resolve,1000));
    if(!button.isConnected||s!==owner)return;
    loaded=await gitCall('load',{id})
   }
  }
  if(!button.isConnected||s!==owner)return;
  if(loaded.recovery?.id===id)throw Error('The current draft is still running. Your edit is here. Retry once it is paused.');
  const f=loaded.saved.pipeline;
  if(f.root!==root||(f.fullSource||f.item||'')!==source||f.impact)throw Error('The source or review state changed. Copy your edit and reopen the latest specification.');
  if(!acceptCheckpoint(owner,owner.gitHead,owner.project.version,loaded))throw Error('Reopen the latest checkpoint before saving.');
  await submitWorkflow({cmd:'reviseSource',item,why});
  $('pop').close();s.branch=0;s.selected=0;navigate('flow')
 }catch(e){status.textContent=e.message}finally{button.disabled=false}
}
