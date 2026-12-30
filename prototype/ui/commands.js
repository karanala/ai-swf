// Presentation adapter only. Python reloads the expected revision, validates and queues work.
let workflowSending=false;
async function submitWorkflow(args){
 if(!gitEnabled)throw Error('Open the local Python workspace to run agents.');
 const owner=s,id=s.project.id,expected=s.gitHead;
 if(workflowSending||gitSaving||s.background||s.saveError)throw Error('Wait for the current checkpoint.');
 workflowSending=true;
 try{
  await gitCall('workflow',{id,expected,human:true,...args});
  const loaded=await gitCall('load',{id});
  if(owner!==s)return;
  if(!acceptCheckpoint(owner,expected,owner.project.version,loaded))throw Error('Project changed. Reopen the latest checkpoint.');
  if(args.cmd==='restart')s.branch=0;
  render()
 }finally{workflowSending=false}
}
async function command(cmd,fields={}){
 if(s.background)return;
 try{await submitWorkflow({cmd,...fields});return true}
 catch(e){notify(e.message);return false}
}
async function flowAction(cmd){
 if(cmd==='export')return downloadText('pilot-decisions.json',JSON.stringify(pipeline().history,null,2),'application/json');
 const args={why:(['approveHoldGuidance','rejectHoldGuidance'].includes(cmd)?$('holdReason'):$('flowReason'))?.value.trim()||'',guidance:$('flowHint')?.value||''};
 if(cmd==='researchHold'){
  args.evidence=[{url:$('holdPublicUrl').value.trim(),text:$('holdPublicExcerpt').value.trim()}];
 }
 if(cmd==='start')Object.assign(args,{item:pipeline().structuredSource?pipeline().item:$('flowItem').value,allNeeds:!!$('allNeeds')?.checked,validation:$('flowVal').checked});
 return command(cmd,args)
}
function generateStage(skip=''){
 return command('generate',{skip,guidance:$('flowHint')?.value||''})
}
function proposeChanges(){return command('propose')}
