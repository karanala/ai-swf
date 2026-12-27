const fs=require('node:fs'),assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/../prototype/index.html','utf8');
const js=html.slice(html.indexOf('let gitRenewal='),html.indexOf('async function gitSave'));
const old='a'.repeat(64),fresh='b'.repeat(64);
async function run(status,second,token=fresh,parallel=false){
 const dataset={session:old},requests=[];
 let renewals=0;
 async function fetch(path,opt){
  assert.equal(opt.redirect,'error');assert.equal(opt.mode,'same-origin');
  if(path==='/'){
   renewals++;assert.equal(opt.cache,'no-store');
   return {ok:true,text:async()=>'<html lang="en" data-ollama="local" data-git="local" data-session="'+token+'">'};
  }
  assert.equal(path,'/artifacts');
  const session=opt.headers['X-TN-Session'];
  requests.push([session,opt.body]);
  if(status===0)throw Error('Network lost');
  const code=session===old?status:second;
  return {ok:code===200,status:code,json:async()=>code===200?{head:'new'}:code===409?{error:'Revision conflict'}:{}};
 }
 const call=new Function('document','fetch',js+';return gitCall')({documentElement:{dataset}},fetch);
 const result=await Promise.allSettled(Array.from({length:parallel?2:1},()=>call('save',{expected:'original'})));
 assert(renewals<=1);
 assert(requests.every(r=>r[1]===JSON.stringify({action:'save',expected:'original'})));
 return {result,requests,renewals};
}
(async()=>{
 let r=await run(403,200,fresh,true);
 assert.equal(r.renewals,1);assert.equal(r.requests.length,4);
 assert(r.result.every(x=>x.value.head==='new'));
 for(const token of ['bad',old,fresh]){
  r=await run(403,403,token);
  assert.match(r.result[0].reason.message,/session expired/);
  assert.equal(r.requests.length,token===fresh?2:1);
 }
 r=await run(403,409);assert.match(r.result[0].reason.message,/Revision conflict/);
 for(const status of [0,409,503]){
  r=await run(status,200);assert.equal(r.requests.length,1);assert.equal(r.renewals,0);
  assert.equal(r.result[0].status,'rejected');
 }
 console.log('Git session renewal, revision conflicts and no ambiguous replay passed');
})().catch(e=>{console.error(e);process.exitCode=1});
