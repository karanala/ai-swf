function sourcePart(f,i){
 const d=f.doc,start=d.ends[i-1]||0,end=d.ends[i];
 return {id:segmentId(i),start,end,text:f.item.slice(start,end)}
}

