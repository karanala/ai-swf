// Test-only dependency injection. No service, real repositories or models required.
const cp=require('child_process'),readline=require('readline'),path=require('path');
async function invoke(state,args,fetch,render,paused,checkpoint){
 const proc=cp.spawn((process.env.TN_PYTHON || 'python3'),['-I','-B',path.join(__dirname,'worker_fixture.py')],{stdio:['pipe','pipe','inherit']});
 const send=x=>proc.stdin.write(JSON.stringify(x)+'\n');
 const stream=readline.createInterface({input:proc.stdout});
 send({state,args,observe:args.observe});
 try{
  for await(const line of stream){
   const msg=JSON.parse(line);
   if(msg.error)throw Error(msg.error);
   if(msg.saved)return msg.saved;
   if(msg.checkpoint)checkpoint(msg.checkpoint);
   if(msg.request){
    const r=await fetch('/assistant',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(msg.request)});
    const data=await r.json();
    send({ok:r.ok,data,...(!r.ok?data:{}),paused:paused()})
   }else{
    try{await render(msg.render);send({ok:true,data:null,paused:paused()})}
    catch(e){send({ok:false,diagramError:true,error:e.message})}
   }
  }
  throw Error('Python fixture exited without a response.')
 }finally{proc.stdin.end()}
}
module.exports=function(...params){
 const source=params.pop().replace('return (async()=>{',`
 let testPaused=false;
 const actualHandle=handle;
 handle=async name=>{
  if(name==='agent:Pause'||name==='pauseSet'){testPaused=true;return}
  return actualHandle(name)
 };
 submitWorkflow=async args=>{
  const f=s.pipeline;
  testPaused=false;
  const result=await fixture({project:s.project,pipeline:f,changes:s.changes,req:s.req,event:s.event,version:s.project.version},args,fetch,renderDiagram,()=>testPaused,value=>{s.pipeline=hydrateProject(value,s.gitHead).pipeline;s.background=true});
  s.background=false;s.pipeline=f;
  const next=hydrateProject(result,s.gitHead);
  for(const k of Object.keys(f))delete f[k];
  Object.assign(f,next.pipeline);
  for(const k of ['changes','req','event'])s[k]=next[k];
  if(!await saveProject())throw Error(s.saveError);
  render()
 };
 return (async()=>{`);
 return new Function('fixture',...params,source).bind(null,invoke)
};
