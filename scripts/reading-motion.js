// Optional reading trace for existing static teaching diagrams.
'use strict';
{
 const buttons=[...document.querySelectorAll('.note-flow-toggle')];
 if(buttons.length&&typeof IntersectionObserver==='function'&&typeof matchMedia==='function'){
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');let active=null,stageIO=null,viewIO=null;
  const sync=()=>{for(const b of buttons){b.textContent=reduced.matches?'Motion disabled':active?.button===b?'Pause trace':'Trace stages';b.setAttribute('aria-label',b.textContent+': '+b.closest('.note-figure').querySelector('figcaption strong').textContent);b.setAttribute('aria-disabled',String(reduced.matches));}};
  const cancel=f=>{delete f.figure.dataset.live;for(const a of f.figure.getAnimations?.({subtree:true})||[])a.cancel()};
  const stop=()=>{stageIO?.disconnect();viewIO?.disconnect();stageIO=null;viewIO=null;if(active){cancel(active);delete active.figure.dataset.reading;for(const li of active.items){li.removeAttribute('data-stage');li.removeAttribute('data-reached')}active=null}sync()};
  const mark=(f,i)=>{if(f.index===i)return;f.index=i;f.items.forEach((li,j)=>{li.toggleAttribute('data-stage',j===i);li.toggleAttribute('data-reached',j<i)})};
  const choose=f=>{if(active!==f||!f.visible||document.hidden||reduced.matches)return;const hi=innerHeight*.5,lo=innerHeight*.25,mid=(hi+lo)/2;let nearest=-1,dist=Infinity;for(const li of f.inBand){const r=li.getBoundingClientRect();if(r.bottom<=lo||r.top>=hi)continue;const d=Math.abs((r.top+r.bottom)/2-mid);if(d<dist){dist=d;nearest=f.items.indexOf(li)}}if(nearest>=0)mark(f,nearest)};
  const watch=f=>{stageIO?.disconnect();f.inBand.clear();const io=new IntersectionObserver(es=>{if(active!==f||stageIO!==io)return;for(const e of es){if(e.isIntersecting)f.inBand.add(e.target);else f.inBand.delete(e.target)}choose(f)},{rootMargin:`-${Math.round(innerHeight*.25)}px 0px -${Math.round(innerHeight*.5)}px 0px`});stageIO=io;f.items.forEach(li=>io.observe(li))};
  const start=button=>{stop();const figure=button.closest('.note-figure'),list=figure.querySelector('.note-flow'),items=[...list.children];const f={button,figure,items,inBand:new Set(),visible:true,index:-1};active=f;figure.dataset.reading='on';figure.dataset.live='on';mark(f,0);sync();watch(f);
   viewIO=new IntersectionObserver(es=>{if(active!==f)return;f.visible=es[0].isIntersecting;if(!f.visible){cancel(f);return}if(!document.hidden&&!reduced.matches){figure.dataset.live='on';choose(f)}});viewIO.observe(figure);
  };
  for(const b of buttons){b.addEventListener('click',()=>{if(reduced.matches)return;if(active?.button===b)stop();else start(b)});b.hidden=false}
  window.addEventListener('resize',()=>{if(active)watch(active)},{passive:true});document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});window.addEventListener('pagehide',stop);if(typeof reduced.addEventListener==='function')reduced.addEventListener('change',stop);sync();
 }
}
