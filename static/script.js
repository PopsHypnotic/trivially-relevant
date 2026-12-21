const factText=document.getElementById('fact-text');
const container=document.getElementById('fact-container');
const shareBtn=document.getElementById('share-btn');
const tipLink=document.getElementById('tip-link');
const mesh=document.getElementById('mesh-gradient');
const loader=document.getElementById('loader-overlay');
let tipUrl='';
const themes={
  nasa:'rgba(138,43,226,.18)',wiki:'rgba(0,255,127,.14)',numbers:'rgba(0,191,255,.14)',
  tip:'rgba(255,215,0,.18)',poetry:'rgba(255,105,180,.14)',art:'rgba(255,165,0,.14)',
  weather:'rgba(135,206,235,.16)',quake:'rgba(255,69,0,.16)',default:'rgba(255,255,255,.06)'};
async function getDiscovery(){
  loader.classList.add('active');container.classList.add('hidden');shareBtn.classList.remove('visible');
  try{
    const r=await fetch('/get-discovery');const data=await r.json();
    setTimeout(()=>{
      factText.innerText=data.content;
      tipUrl=data.url||'';
      tipLink.innerHTML='';
      if(data.is_tip&&tipUrl){
        const a=document.createElement('a');
        a.href=tipUrl;a.target='_blank';a.rel='noopener';
        a.innerText=tipUrl.replace('https://','');
        tipLink.appendChild(a);tipLink.classList.remove('hidden');
      }else{tipLink.classList.add('hidden');}
      mesh.style.background=`radial-gradient(circle at 50% 50%, ${themes[data.type]||themes.default} 0%, transparent 80%)`;
      loader.classList.remove('active');container.classList.remove('hidden');shareBtn.classList.add('visible');
      shareBtn.innerText='Capture Discovery';
    },500);
  }catch(e){
    factText.innerText='The void is silent. Check your connection.';
    loader.classList.remove('active');container.classList.remove('hidden');
  }
}
shareBtn.addEventListener('click',e=>{
  e.stopPropagation();
  const text=`"${factText.innerText}" — via Trivially Relevant.`;
  if(navigator.share){navigator.share({title:'Trivially Relevant',text,url:window.location.href});}
  else{navigator.clipboard.writeText(text);shareBtn.innerText='Copied to Clipboard';
    setTimeout(()=>shareBtn.innerText='Capture Discovery',2000);}
});
document.body.addEventListener('click',e=>{if(!e.target.closest('#share-btn')&&!e.target.closest('#tip-link a'))getDiscovery();});
window.onload=getDiscovery;
