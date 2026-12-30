const webReviews=new Map();
function webReviewLink(){
 const review=webReviews.get(s.project?.id);
 if(!review||!s.project?.id||!s.pipeline?.approved?.[0])return '';
 return '<a class="btn primary" target="_blank" rel="noopener" href="/web-review/'+encodeURIComponent(s.project.id)+'">'+(review.approved?'Approved':'Review')+' web SYS.2 · '+Number(review.count)+' ↗</a>'
}

function webRequirementsPanel(){
 const review=webReviews.get(s.project?.id);
 if(s.view!=='requirements'||!review?.requirements?.length)return '';
 const issues=new Map();
 for(const issue of review.issues||[]){
  if(!issues.has(issue.id))issues.set(issue.id,[]);
  issues.get(issue.id).push(issue.reason);
 }
 const entries=review.requirements.map(row=>
  '<article class="pad"><h3>'+esc(row.id)+'</h3><p class="projectText">'+esc(row.statement)+'</p>'+
  '<p><b>Acceptance criteria</b></p><p class="projectText">'+esc(row.acceptance_criteria)+'</p>'+
  '<small>Stakeholder inputs · '+esc(row.parent_ids.join(' · '))+'</small>'+
  (issues.has(row.id)?'<ul>'+issues.get(row.id).map(text=>'<li>'+esc(text)+'</li>').join('')+'</ul>':'')+
  '</article>').join('');
 return section('SYS.2 · System requirements','<div class="stack">'+entries+'</div>',
  tag((review.approved?'Approved':'Awaiting review')+' · '+review.requirements.length,review.approved?'good':'warn')+webReviewLink());
}

function webArchitecturePanel(){
 const review=webReviews.get(s.project?.id), architecture=review?.systemArchitecture;
 if(s.view!=='design'||!architecture)return '';
 const reviewLink='<a class="btn" target="_blank" rel="noopener" href="/web-review/'+encodeURIComponent(s.project.id)+'/SYS.3">'+
  (architecture.approved?'View SYS.3 approval':'Review SYS.3')+' ↗</a>';
 const inputs=new Map((review.requirements||[]).map(row=>[row.id,row]));
 const contracts=architecture.nodes.map(node=>'<article class="pad"><h3>'+esc(node.id+' · '+node.component)+'</h3>'+
  '<p>'+esc(node.statement)+'</p>'+
  ['responsibility','interface','request','response','authorization','error_behavior','acceptance_criteria'].map(key=>
   '<p><b>'+esc(key.replaceAll('_',' '))+'</b> · '+esc(node[key]||'')+'</p>').join('')+
  '<details><summary>Approved SYS.2 inputs · '+node.parent_ids.length+'</summary>'+
  '<ul>'+node.parent_ids.map(id=>'<li><b>'+esc(id)+'</b> · '+esc(inputs.get(id)?.statement||'')+'</li>').join('')+
  '</ul></details></article>').join('');
 return section('SYS.3 · System architecture','<div id="webArchitecture">'+
  '<div class="pad"><h3>PlantUML trace diagram · Review preview</h3>'+
  '<div class="diagram" data-uml>Rendering locally…</div><pre class="projectText">'+esc(architecture.puml)+'</pre>'+
  '<details><summary>PlantUML source</summary><pre class="projectText">'+esc(architecture.puml)+'</pre></details></div>'+
  contracts+'</div>',tag(architecture.approved?'Architecture approved':'Awaiting architecture approval',architecture.approved?'good':'warn')+reviewLink);
}
