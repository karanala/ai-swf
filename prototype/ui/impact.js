function reach(links,i){
 function walk(from,to){
  const found=new Set([i]);
  for(const j of found)for(const l of links)if(l[from]===j)found.add(l[to]);
  return found
 }
 const up=walk('to','from'),down=walk('from','to');
 return {up,down,dir:j=>j===i?'Selected':up.has(j)?'Upstream':down.has(j)?'Downstream':''}
}

