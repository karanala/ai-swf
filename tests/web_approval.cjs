const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/../agents/core/web_review.html','utf8');
assert.match(html,/<details open hidden id="approval">/);
assert.match(html,/id="confirm" type="checkbox"/);
const controls={},calls=[];
const element=()=>({value:'',checked:false,append(){},replaceChildren(){},focus(){}});
const document={getElementById:id=>controls[id]??=element(),createElement:element};
document.getElementById('records').textContent=JSON.stringify({session:'fixture',basis:'fixture',id:'demo',parents:[],graph:{nodes:[],tests:[],issues:[]}});
const fetch=async(url,options)=>{
 calls.push(JSON.parse(options.body));
 return calls.length===1?{status:403}:{status:200,ok:true,json:async()=>({approved:true})}
};
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{document,fetch,scrollTo(){}});
(async()=>{
 const click=controls.gate.onclick;
 await click();assert.match(controls.notice.textContent,/reviewer name/);
 document.getElementById('engineer').value='Reviewer';
 await click();assert.match(controls.notice.textContent,/rationale/);
 document.getElementById('reason').value='Synthetic';
 await click();assert.equal(calls.length,0);
 controls.confirm.checked=true;
 await click();assert.match(controls.notice.textContent,/expired/);assert.equal(controls.gate.disabled,false);
 await click();assert.equal(calls[1].confirm,'APPROVE SYS.2');assert.equal(calls[1].human,true);
 assert.equal(controls.approval.hidden,true);assert.match(controls.decision.textContent,/saved locally/);
})().catch(e=>{console.error(e);process.exitCode=1})
