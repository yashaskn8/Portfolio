// Conceptual animated light paths over the original art; no live engine or network.
'use strict';
{
 const field=document.getElementById('hero-field'),button=document.getElementById('hero-motion'),light=document.getElementById('hero-light'),label=document.getElementById('hero-motion-state');
 if(field&&button&&light&&label&&typeof matchMedia==='function'&&typeof IntersectionObserver==='function'&&typeof requestAnimationFrame==='function'){
  const reduced=matchMedia('(prefers-reduced-motion: reduce)'),fine=matchMedia('(hover: hover) and (pointer: fine)');
  let enabled=false,inView=false,pageLive=true,remaining=0,frame=null,latest=null,next=null,end=null,touch=null;
  const allowed=()=>enabled&&inView&&pageLive&&!document.hidden&&!reduced.matches;
  const hideLight=()=>{if(frame!==null){cancelAnimationFrame(frame);frame=null}latest=null;delete field.dataset.light;light.style.removeProperty('transform')};
  const stop=()=>{if(next!==null){clearTimeout(next);next=null}if(end!==null){clearTimeout(end);end=null}hideLight();touch=null;delete field.dataset.pulse;delete field.dataset.motionActive};
  const syncButton=()=>{const name=reduced.matches?'Motion disabled':enabled?'Pause artwork':'Animate artwork';if(label.textContent!==name)label.textContent=name;button.setAttribute('aria-disabled',String(reduced.matches));button.title=reduced.matches?'Your reduced-motion preference is active.':'Play or pause conceptual artwork motion.'};
  const schedule=(delay=7000)=>{if(!allowed()||remaining<=0||next!==null||end!==null)return;next=setTimeout(()=>{next=null;if(!allowed()||remaining<=0)return;if(startPulse())remaining--},delay)};
  const startPulse=()=>{if(!allowed()||end!==null)return false;if(next!==null){clearTimeout(next);next=null}field.dataset.pulse='on';end=setTimeout(()=>{end=null;delete field.dataset.pulse;schedule()},1550);return true};
  const reconcile=()=>{if(!allowed()){stop();return}field.dataset.motionActive='on';schedule(remaining===3?0:7000)};
  button.addEventListener('click',()=>{if(reduced.matches)return;enabled=!enabled;remaining=enabled?3:0;syncButton();reconcile()});
  const draw=()=>{frame=null;if(!allowed()||!latest)return;const r=field.getBoundingClientRect(),x=Math.max(0,Math.min(r.width,latest[0]-r.left)),y=Math.max(0,Math.min(r.height,latest[1]-r.top));light.style.transform=`translate3d(${x.toFixed(1)}px,${y.toFixed(1)}px,0) translate(-50%,-50%)`;field.dataset.light='on'};
  field.addEventListener('pointermove',e=>{if(!allowed()||!fine.matches||!['mouse','pen'].includes(e.pointerType)||button.contains(e.target)){hideLight();return}latest=[e.clientX,e.clientY];if(frame===null)frame=requestAnimationFrame(draw)},{passive:true});
  field.addEventListener('pointerleave',()=>{touch=null;hideLight()});field.addEventListener('pointercancel',()=>{touch=null;hideLight()});
  field.addEventListener('pointerdown',e=>{touch=allowed()&&e.pointerType==='touch'&&e.isPrimary&&!button.contains(e.target)?{id:e.pointerId,x:e.clientX,y:e.clientY}:null},{passive:true});
  field.addEventListener('pointerup',e=>{if(touch&&e.pointerType==='touch'&&e.isPrimary&&e.pointerId===touch.id&&!button.contains(e.target)&&Math.hypot(e.clientX-touch.x,e.clientY-touch.y)<=10)startPulse();touch=null},{passive:true});
  new IntersectionObserver(entries=>{const e=entries[entries.length-1];inView=e.isIntersecting&&e.intersectionRatio>=.15;reconcile()},{threshold:[0,.15]}).observe(field);
  document.addEventListener('visibilitychange',reconcile);window.addEventListener('pagehide',()=>{pageLive=false;stop()});window.addEventListener('pageshow',()=>{pageLive=true;reconcile()});
  const onReduced=()=>{if(reduced.matches){enabled=false;remaining=0}syncButton();reconcile()};if(typeof reduced.addEventListener==='function')reduced.addEventListener('change',onReduced);else if(typeof reduced.addListener==='function')reduced.addListener(onReduced);
  if(typeof fine.addEventListener==='function')fine.addEventListener('change',hideLight);
  syncButton();button.hidden=false;
 }
}
// A deliberate domain change draws only the active conceptual signal.
{
 const atlas=document.querySelector('.premium-atlas');
 if(atlas&&typeof matchMedia==='function'){
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');let effect=null;
  const cancel=()=>{if(effect){effect.cancel();effect=null}};
  atlas.addEventListener('change',e=>{
   if(!e.target.matches('input[name="atlas-mode"]'))return;cancel();
   if(reduced.matches||document.hidden)return;
   const trace=atlas.querySelector(e.target.id==='atlas-runtime'?'.atlas-figure-runtime .premium-trace':'.atlas-figure-program .premium-trace');
   if(trace&&typeof trace.animate==='function')effect=trace.animate([{strokeDashoffset:'760'},{strokeDashoffset:'0'}],{duration:360,easing:'cubic-bezier(.2,.7,.2,1)'});
  });
  document.addEventListener('visibilitychange',()=>{if(document.hidden)cancel()});window.addEventListener('pagehide',cancel);
  if(typeof reduced.addEventListener==='function')reduced.addEventListener('change',cancel);
 }
}
