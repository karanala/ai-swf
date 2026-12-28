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
function openSpecification(){
 if(!s.project)return;
 const f=pipeline(),source=f.fullSource||f.item||'';
 const editable=gitEnabled&&!s.background&&!f.busy&&!f.impact&&!gitSaving;
 modal('Input specification · '+esc(s.project.name),
  '<p>'+esc(s.project.origin||'Reviewed text')+' · '+esc(f.root||'Draft source')+'</p>'+
  '<label class="form">Source text<textarea id="specificationText" rows="14" '+(editable?'':'readonly')+'>'+esc(source)+'</textarea></label>'+
  (editable?'<label class="form">Change rationale<textarea id="specificationReason" rows="2" maxlength="800"></textarea></label>'+
   '<small>Saving starts a new source revision. Previous approvals stay in Git history. Requirements, design, code and tests return through their review gates.</small>'+
   btn('saveSpecification','Save revision and start revalidation','','primary'):
   '<small>Pause generation or finish the open review before editing.</small>')+specificationImpact(f));
}
async function saveSpecification(){
 const item=$('specificationText').value,why=$('specificationReason').value.trim();
 if(!item.trim()||!why)return notify('Enter a source specification and change rationale.');
 if(item.trim()===(pipeline().fullSource||pipeline().item||'').trim())return notify('The specification is unchanged.');
 if(!confirm('Save a new source revision and send previous artifacts through review again?'))return;
 if(await command('reviseSource',{item,why})){
  $('pop').close();s.branch=0;s.selected=0;navigate('flow')
 }
}
