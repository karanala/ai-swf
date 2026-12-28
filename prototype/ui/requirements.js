function sourcePart(f,i){
 const d=f.doc,start=d.ends[i-1]||0,end=d.ends[i];
 const m=f.structuredSource,link=m?.segments[i];
 const evidence=link?{elements:link.elements.map(j=>m.elements[j]),definition:link.definition===null?null:m.definitions[link.definition],skipped:link.skip}:undefined;
 return {id:segmentId(i),start,end,text:f.item.slice(start,end),...(evidence?{evidence}:{})}
}

