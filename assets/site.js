// menu
const burger=document.querySelector('.burger'),nav=document.querySelector('.site-nav');
const toggleNav=()=>{const o=nav.classList.toggle('open');burger&&burger.setAttribute('aria-expanded',o);document.querySelector('.sb-section')?.setAttribute('aria-expanded',o);};
if(burger){burger.addEventListener('click',toggleNav);}
document.querySelector('.sb-section')?.addEventListener('click',toggleNav);
document.querySelectorAll('.nav-item').forEach(li=>{
  const top=li.querySelector('.nav-top');
  top.addEventListener('click',e=>{ if(window.innerWidth<=900 && !li.classList.contains('open') && li.querySelector('.dropdown a')){ e.preventDefault(); document.querySelectorAll('.nav-item.open').forEach(x=>x!==li&&x.classList.remove('open')); li.classList.add('open'); } });
});
// carousel
document.querySelectorAll('.carousel').forEach(c=>{
  const t=c.querySelector('.track'),slides=[...t.children],count=c.querySelector('.c-count');
  const go=d=>{const i=Math.round(t.scrollLeft/t.clientWidth)+d;t.scrollTo({left:Math.max(0,Math.min(slides.length-1,i))*t.clientWidth,behavior:'smooth'})};
  c.querySelector('.c-prev')?.addEventListener('click',()=>go(-1));
  c.querySelector('.c-next')?.addEventListener('click',()=>go(1));
  t.addEventListener('scroll',()=>{const i=Math.round(t.scrollLeft/t.clientWidth);if(count)count.textContent=(i+1)+'/'+slides.length;slides.forEach((s,k)=>{const v=s.querySelector('video');if(v&&k!==i)v.pause();});},{passive:true});
});
// news filters
const F={ibiza:['ibiza','amnesia','pacha','dc-10','circoloco','unvrs','ushua'],festivals:['creamfields','burning man','arc music','ade','festival'],releases:['u know me','cheri cheri','breaking point','release','slacker']};
const grid=document.getElementById('newsgrid');
if(grid){
  const apply=f=>{document.querySelectorAll('.filters button').forEach(b=>b.classList.toggle('on',b.dataset.f===f));
    grid.querySelectorAll('.card').forEach(c=>{const tags=c.dataset.tags.toLowerCase();c.style.display=(!f||F[f].some(k=>tags.includes(k)))?'':'none';});};
  document.querySelectorAll('.filters button').forEach(b=>b.addEventListener('click',()=>{apply(b.dataset.f);history.replaceState(null,'',b.dataset.f?'#'+b.dataset.f:'#')}));
  const h=location.hash.replace('#','');if(F[h])apply(h);
  window.addEventListener('hashchange',()=>{const h=location.hash.replace('#','');apply(F[h]?h:'')});
}
// count-up (about page)
const counters=document.querySelectorAll('.count');
if(counters.length){
  const fmt=n=>n.toLocaleString('en-US');
  const run=el=>{const to=+el.dataset.to,t0=performance.now(),dur=1800;const step=now=>{const k=Math.min(1,(now-t0)/dur);const e=1-Math.pow(1-k,3);el.textContent=fmt(Math.round(to*e));if(k<1)requestAnimationFrame(step);};requestAnimationFrame(step);};
  const reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  counters.forEach(el=>reduced?el.textContent=(+el.dataset.to).toLocaleString('en-US'):run(el));
}
// opening screen (home): press play -> the line becomes a sound wave, four soft kicks, the screen opens. Once per browser session.
const intro=document.getElementById('intro');
if(intro){
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const kicks=()=>{try{const A=window.AudioContext||window.webkitAudioContext;if(!A)return;const c=new A(),m=c.createGain();m.gain.value=.32;m.connect(c.destination);
    for(let i=0;i<4;i++){const t=c.currentTime+.03+i*.476,o=c.createOscillator(),g=c.createGain();o.type='sine';o.frequency.setValueAtTime(150,t);o.frequency.exponentialRampToValueAtTime(44,t+.13);
      g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(i<3?1:.5,t+.008);g.gain.exponentialRampToValueAtTime(.0001,t+.3);o.connect(g);g.connect(m);o.start(t);o.stop(t+.32);}
    setTimeout(()=>c.close(),2600);}catch(e){}};
  const open=()=>{intro.classList.add('out');document.documentElement.classList.remove('intro-on');setTimeout(()=>intro.remove(),1100);};
  const play=()=>{if(intro.classList.contains('on'))return;intro.classList.add('on');try{sessionStorage.setItem('tsm-intro','1')}catch(e){}
    if(reduced){open();return;}kicks();setTimeout(open,1450);};
  intro.addEventListener('click',play);
  document.addEventListener('keydown',e=>{if(intro.isConnected&&!intro.classList.contains('on')&&(e.key==='Enter'||e.key===' '||e.key==='Escape')){e.preventDefault();play();}});
}
// YouTube and Instagram play on the site: the thumbnail becomes the player
document.addEventListener('click',e=>{
  if(e.metaKey||e.ctrlKey||e.shiftKey||e.button)return;
  const y=e.target.closest('a.yt[data-yt]');
  if(y){e.preventDefault();const d=document.createElement('div');d.className=y.className+' on';
    d.innerHTML='<iframe src="https://www.youtube-nocookie.com/embed/'+encodeURIComponent(y.dataset.yt)+'?autoplay=1&rel=0" title="YouTube video" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe>';
    y.replaceWith(d);return;}
  const g=e.target.closest('a.btd[data-ig]');
  if(g){e.preventDefault();const m=document.createElement('div');m.className='ig-modal';
    m.innerHTML='<button class="ig-close" aria-label="Close">×</button><iframe src="https://www.instagram.com/p/'+encodeURIComponent(g.dataset.ig)+'/embed/" title="Instagram reel" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen scrolling="no"></iframe>';
    const close=()=>{m.remove();document.removeEventListener('keydown',esc)};const esc=k=>{if(k.key==='Escape')close()};
    m.addEventListener('click',x=>{if(x.target===m||x.target.classList.contains('ig-close'))close()});document.addEventListener('keydown',esc);document.body.appendChild(m);}
});
