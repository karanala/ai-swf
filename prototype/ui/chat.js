async function askChat(){
 const q=$('chatText').value.trim(),owner=s,thread=s.thread;
 if(!q||s.chatBusy)return;
 if(!liveOllama)return notify('Use the local launcher for chat.');
 const {page,focused,target}=chatContext();
 const previous=thread.slice(-4).map(m=>m.by+' '+m.text).join('\n').slice(-800);
 const body=JSON.stringify({mode:'ask',workspace:true,kind:assistantLabels[s.view]?s.view:'requirements',target,previous,instruction:q});
 if(privateData(body))return notify('Possible credential detected. Remove it before asking.');
 s.chatDraft='';s.chatBusy=true;thread.push({me:true,by:'You · '+page,text:q});showChat();
 try{
  const r=await fetch('/assistant',{method:'POST',credentials:'omit',headers:{'Content-Type':'application/json'},body});
  const d=await r.json();if(!r.ok||!d.text)throw Error(d.error||'No reply.');
  thread.push({by:d.model+' · '+(focused||page),text:d.text})
 }catch(e){thread.push({by:'Request held',text:e.message})}
 finally{owner.chatBusy=false;if(owner===s)showChat()}
}
