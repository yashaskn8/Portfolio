// Playback reuses the fixed, synthetic incident narrative. No network or engine calls.
{
const player=document.getElementById('ops-player');
if(player){
 const missingControl=document.getElementById('toy-missing');
 const byId=id=>document.getElementById(id);
 const stages=[...player.querySelectorAll('[data-ops-stage]')];
 const play=byId('ops-play'),prev=byId('ops-prev'),next=byId('ops-next'),reset=byId('ops-reset');
 const state=byId('ops-play-state'),counter=byId('ops-stage-counter'),heading=byId('ops-stage-heading'),description=byId('ops-stage-text'),status=byId('ops-player-status');
 let position=0,timer=null;
 const content=()=>[
 ['Baseline · 100 ms','The illustrative latency observation establishes a starting point for comparison.'],
 missingControl.checked?['Dependency observation withheld','This signal is withheld in the teaching example. An unknown dependency state does not establish the origin.']:['Dependency · connection error','The earlier dependency error is a possible contributor. Temporal order alone does not prove causality.'],
 ['Orders · rising latency','The example records a later rise in orders latency. Compare dependency signals and competing hypotheses.'],
 ['Checkout · rising latency',missingControl.checked?'The upstream symptom is visible, but unavailable dependency evidence leaves the origin unresolved.':'The dependency error precedes upstream symptoms. It is a plausible contributor, not a confirmed cause.']
 ];
 const put=(node,value)=>{if(node.textContent!==value)node.textContent=value};
 const attr=(node,key,value)=>{if(node.getAttribute(key)!==value)node.setAttribute(key,value)};
 const render=()=>{
  stages.forEach((button,index)=>{if(index===position)attr(button,'aria-current','step');else if(button.hasAttribute('aria-current'))button.removeAttribute('aria-current')});
  put(byId('ops-stage-observation'),missingControl.checked?'Withheld':'Connection error');
  const [title,body]=content()[position];put(heading,title);put(description,body);
  put(counter,'SIGNAL '+String(position+1).padStart(2,'0')+' / 04');
  const playing=timer!==null;put(play,playing?'Pause':'Play');put(state,playing?'Playing':'Paused');
  attr(prev,'aria-disabled',String(position===0));attr(next,'aria-disabled',String(position===3));
  put(status,'Stage '+(position+1)+' of 4. '+title+'. '+(playing?'Playing.':'Paused.'));
 };
 const stop=()=>{if(timer!==null){clearInterval(timer);timer=null}render()};
 const move=index=>{position=Math.max(0,Math.min(3,index));stop()};
 play.addEventListener('click',()=>{
  if(timer!==null){stop();return}
  if(position===3)position=0;
  timer=setInterval(()=>{position++;if(position===3){stop()}else render()},2000);render();
 });
 prev.addEventListener('click',()=>{if(position>0)move(position-1)});
 next.addEventListener('click',()=>{if(position<3)move(position+1)});
 reset.addEventListener('click',()=>move(0));
 stages.forEach((button,index)=>button.addEventListener('click',()=>move(index)));
 missingControl.addEventListener('change',stop);
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
 window.addEventListener('pagehide',stop);
 window.addEventListener('pageshow',()=>setTimeout(render,0));
 player.addEventListener('focusin',event=>{if(timer!==null&&event.target!==play)stop()});
 if('IntersectionObserver' in window)new IntersectionObserver(entries=>{if(entries.some(entry=>!entry.isIntersecting)&&timer!==null)stop()}).observe(player);
 render();player.hidden=false;
}
}
