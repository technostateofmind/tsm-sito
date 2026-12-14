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
