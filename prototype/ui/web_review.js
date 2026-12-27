const webReviews=new Map();
function webReviewLink(){
 const review=webReviews.get(s.project?.id);
 if(!review||!s.project?.id||!s.pipeline?.approved?.[0])return '';
 return '<a class="btn primary" target="_blank" rel="noopener" href="/web-review/'+encodeURIComponent(s.project.id)+'">'+(review.approved?'Approved':'Review')+' web SYS.2 · '+Number(review.count)+' ↗</a>'
}
