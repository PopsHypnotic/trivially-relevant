const factText=document.getElementById('fact-text');
const container=document.getElementById('fact-container');
const shareBtn=document.getElementById('share-btn');
const tipLink=document.getElementById('tip-link');
const mesh=document.getElementById('mesh-gradient');
const loader=document.getElementById('loader-overlay');
let tipUrl='';
const themes={
  nasa:['#1b0533','#4b0082','#8a2be2'],wiki:['#021a10','#065f46','#00ff7f'],
  numbers:['#001a33','#0369a1','#00bfff'],useless:['#1a1a02','#854d0e','#facc15'],
  advice:['#2a0a12','#9f1239','#fb7185'],quote:['#17102e','#5b21b6','#a78bfa'],
  poetry:['#2b0a1e','#be185d','#ff69b4'],art:['#2a1503','#b45309','#ffa500'],
  xkcd:['#0a0a0a','#374151','#e5e7eb'],country:['#02181a','#0f766e','#2dd4bf'],
  pokemon:['#2a0505','#b91c1c','#fbbf24'],quake:['#2a0d02','#c2410c','#ff4500'],
  weather:['#0a1a2e','#0369a1','#87ceeb'],tip:['#2a2002','#a16207','#ffd700'],
  fallback:['#111111','#333333','#888888']};
let busy=false;
async function getDiscovery(){
  if(busy)return;busy=true;
  container.classList.add('hidden');shareBtn.classList.remove('visible');
  const fadeOut=new Promise(res=>setTimeout(res,650));
  try{
    const [r]=await Promise.all([fetch('/get-discovery'),fadeOut]);
    const data=await r.json();
    {
      factText.innerText=data.content;
      tipUrl=data.url||'';
      tipLink.innerHTML='';
      if(data.is_tip&&tipUrl){
        const a=document.createElement('a');
        a.href=tipUrl;a.target='_blank';a.rel='noopener';
        a.innerText=tipUrl.replace('https://','');
        tipLink.appendChild(a);tipLink.classList.remove('hidden');
      }else{tipLink.classList.add('hidden');}
      const pal=themes[data.type]||themes.fallback;
      document.body.style.background=pal[0];
      mesh.style.background=`radial-gradient(circle at 20% 20%, ${pal[2]}66 0%, transparent 55%),radial-gradient(circle at 80% 85%, ${pal[1]}99 0%, transparent 60%),radial-gradient(circle at 50% 50%, ${pal[1]}55 0%, transparent 80%)`;
      requestAnimationFrame(()=>{container.classList.remove('hidden');shareBtn.classList.add('visible');});
      shareBtn.innerText='Capture Discovery';
    }
  }catch(e){
    factText.innerText='The void is silent. Check your connection.';
    container.classList.remove('hidden');
  }finally{busy=false;}
}
shareBtn.addEventListener('click',e=>{
  e.stopPropagation();
  const text=`"${factText.innerText}" — via Trivially Relevant.`;
  if(navigator.share){navigator.share({title:'Trivially Relevant',text,url:window.location.href});}
  else{navigator.clipboard.writeText(text+' '+window.location.href);shareBtn.innerText='Copied to Clipboard';
    setTimeout(()=>shareBtn.innerText='Capture Discovery',2000);}
});
document.body.addEventListener('click',e=>{if(!e.target.closest('#share-btn')&&!e.target.closest('#tip-link a'))getDiscovery();});
window.onload=getDiscovery;
