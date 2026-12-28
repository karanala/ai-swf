let generationActivity=null,activityRequest=false,activityUnavailable=false;
function checkpointOutput(state){
 const f=state?.pipeline;
 if(!f)return null;
 const doc=f.doc,batch=f.batch;
 let output;
 if(f.impact){
  const row=[...f.impact.rows].reverse().find(r=>r.proposal);
  if(row)output={id:row.id,worker:'Impact review',model:row.proposal.model,text:row.proposal.text};
 }else if(doc&&!f.approved[0]&&doc.done){
  const [first,end]=doc.batches[doc.done-1];
  if(end>doc.rows.length)return null;
  const lines=doc.rows.slice(first,end).flatMap((rows,k)=>rows.map(text=>segmentId(first+k)+' · '+text));
  output={id:'Chunk '+doc.done,worker:'Requirements author',model:doc.model,
   text:lines.join('\n')||'No requirements proposed for this chunk.'};
 }else{
  const row=batch?.rows.at(-1)||f.pending, stage=batch?.rows.length?batch.i:f.pending?.i;
  if(row&&Number.isInteger(stage))output={id:row.id||shortStages[stage],worker:stageName(stage),model:row.model,text:row.text};
 }
 if(!output?.text)return null;
 return {...output,revision:state.gitHead,truncated:output.text.length>2400,text:output.text.slice(0,2400)}
}
function projectActivity(info,state){
 const selected=state?.project?.id;
 if(!selected)return '';
 const job=info?.projects?.find(row=>row.id===selected);
 const inference=info?.inference?.project===selected?info.inference:null;
 const output=info?.outputs?.[selected]||checkpointOutput(state);
 const status=job?.pause?job.state:inference?.status||
  (job?.state==='Python generation'?'Preparing or waiting for local inference':job?.state)||
  (info?'No active generation':'Checking…');
 const count=job?.total?'<progress aria-label="Saved milestone progress" max="'+job.total+'" value="'+job.completed+'"></progress><small>'+job.completed+' / '+job.total+' '+esc(job.unit)+' saved</small>':'';
 const task=job?[job.stage,job.current,job.attempt?'Attempt '+job.attempt:''].filter(Boolean).join(' · '):'';
 return '<div class="projectActivityBody"><div class="between"><strong>'+esc(state.project.name)+'</strong><span>'+esc(status)+'</span></div>'+
  (task?'<p>'+esc(task)+'</p>':'')+(inference?.model?'<small>Local Ollama · '+esc(inference.model)+'</small>':'')+count+
  (output?'<h3>Latest saved output · '+esc(output.id)+'</h3>'+
    '<small>'+esc([output.worker,output.model,'Draft',output.revision?.slice(0,10)].filter(Boolean).join(' · '))+'</small>'+
    '<pre>'+esc(output.text)+(output.truncated?'\n… Preview shortened. See the artifact stage for the full draft.':'')+'</pre>':
    '<p>No saved draft output at this checkpoint.</p>')+'</div>'
}
function generationPanel(){
 return '<section class="projectActivity" aria-label="Live project generation"><h2>Live project generation</h2>'+
  '<div id="generationActivity">'+projectActivity(generationActivity,s)+'</div>'+
  '<small id="generationActivityStatus" role="status">Refreshes about every 3 seconds · Outputs appear after a checkpoint is saved</small></section>'
}
function paintGenerationActivity(){
 const box=$('generationActivity'),status=$('generationActivityStatus');
 if(!box)return;
 const html=projectActivity(generationActivity,s);
 if(box.dataset.last!==html){box.innerHTML=html;box.dataset.last=html}
 status.textContent=activityUnavailable?'Live status unavailable. Showing the last saved output.':'Refreshes about every 3 seconds · Outputs appear after a checkpoint is saved'
}
async function pollGenerationActivity(){
 if(!$('generationActivity')||!gitEnabled||activityRequest)return;
 activityRequest=true;
 try{
  const session=document.documentElement.dataset.session;
  const response=await fetch('/activity',{headers:{'X-TN-Session':session},cache:'no-store',
   credentials:'omit',mode:'same-origin',redirect:'error',signal:AbortSignal.timeout(5000)});
  if(response.status===403)await renewGitSession(session);
  if(!response.ok)throw Error('Activity unavailable');
  generationActivity=await response.json();activityUnavailable=false
 }catch(e){activityUnavailable=true}
 finally{activityRequest=false;paintGenerationActivity()}
}
