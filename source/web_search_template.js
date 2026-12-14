const input=document.querySelector('#query'), out=document.querySelector('#results'), count=document.querySelector('#count');
function splitTitle(entry){
  const prefix=entry.name + ' ';
  if(entry.title.startsWith(prefix)){
    return {command: entry.name, desc: entry.title.slice(prefix.length).trim()};
  }
  return {command: entry.name, desc: entry.title.trim()};
}
function search(){
  const q=input.value.trim().toLowerCase();
  const tokens=q.split(/\s+/).filter(Boolean);
  const ranked=entries.map(e=>{
    const title=(e.name+' '+e.title+' '+e.keywords).toLowerCase();
    const all=(title+' '+e.group+' '+e.text).toLowerCase();
    return {e,score:(e.name===q?100:0)+(title.includes(q)?20:0)+tokens.filter(t=>title.includes(t)).length,match:tokens.every(t=>all.includes(t))};
  }).filter(x=>x.match).sort((a,b)=>b.score-a.score||a.e.name.localeCompare(b.e.name));
  count.textContent='총 '+ranked.length+'개';
  out.replaceChildren();
  for(const {e} of ranked){
    const parts=splitTitle(e);
    const li=document.createElement('li');
    const a=document.createElement('a');
    const title=document.createElement('div');
    const cmd=document.createElement('span');
    const desc=document.createElement('span');
    const group=document.createElement('div');
    a.href=e.url;
    a.className='result-link';
    title.className='result-title';
    cmd.className='cmd-name';
    desc.className='cmd-desc';
    group.className='cmd-group';
    cmd.textContent=parts.command;
    desc.textContent=parts.desc;
    group.textContent=e.group.replace(/\s+/g,' ').trim();
    title.append(cmd,desc);
    a.append(title,group);
    li.append(a);
    out.append(li);
  }
}
input.addEventListener('input',search);
search();
