// Playback presents recorded controlled qualification rows. No network or engine calls.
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
 ['P05 · Healthy','Five analyzed observations; no signals or ranked candidates in the healthy case.'],
 missingControl.checked?['P13 · Missing telemetry','Separate recorded case: one analyzed observation and no detected signal.']:['P06 · Target unavailable','Five analyzed observations; the report records service_degradation.'],
 missingControl.checked?['P13 · Abstained','No ranked root; high uncertainty. This is a separate observation set, not a rerun of P06.']:['P06 · Ranked origin','First candidate prom-app-target; elevated uncertainty. The expected controlled origin matched; a controlled restoration postcondition was verified. No effect was authorized.'],
 ['P07 · Healthy after restoration','Five analyzed observations; no signals or ranks. This recorded restoration belongs to P07, not P13.']
 ];
 const recordedSummary=[[5,'No signals','Healthy'],[5,'Service degradation','Operational failure'],[5,'Service degradation','#1: prom-app-target'],[5,'No signals','Healthy after restoration']];
 const comparisonSummary=[recordedSummary[0],[1,'No signals','Insufficient evidence'],[1,'No ranked root','Abstained; high uncertainty'],recordedSummary[3]];
 const scrub=byId('ops-scrub'),marks=[...player.querySelectorAll('.ops-event-marks i')];
 const put=(node,value)=>{if(node.textContent!==value)node.textContent=value};
 const attr=(node,key,value)=>{if(node.getAttribute(key)!==value)node.setAttribute(key,value)};
 const render=()=>{
  stages.forEach((button,index)=>{if(index===position)attr(button,'aria-current','step');else if(button.hasAttribute('aria-current'))button.removeAttribute('aria-current')});
  put(byId('ops-stage-case'),missingControl.checked?'P13':'P06');put(byId('ops-stage-rank-case'),missingControl.checked?'P13':'P06');put(byId('ops-stage-observation'),missingControl.checked?'Telemetry gap':'Target down');put(byId('ops-stage-rank'),missingControl.checked?'Abstained':'Target first');
  const [title,body]=content()[position];put(heading,title);put(description,body);
  const [count,assessment,disposition]=(missingControl.checked?comparisonSummary:recordedSummary)[position];put(byId('ops-replay-count'),String(count));put(byId('ops-replay-assess'),assessment);put(byId('ops-replay-result'),disposition);marks.forEach((mark,i)=>{const filled=i<count;if(mark.hasAttribute('data-recorded')!==filled)mark.toggleAttribute('data-recorded',filled)});if(scrub.value!==String(position))scrub.value=String(position);attr(scrub,'aria-valuetext',title);
  put(counter,'SIGNAL '+String(position+1).padStart(2,'0')+' / 04');
  const playing=timer!==null;put(play,playing?'Pause':'Play');put(state,playing?'Playing':'Paused');
  attr(prev,'aria-disabled',String(position===0));attr(next,'aria-disabled',String(position===3));
  put(status,'Stage '+(position+1)+' of 4. '+title+'. '+(playing?'Playing.':'Paused.'));
 };
 const stop=()=>{if(timer!==null){clearInterval(timer);timer=null}render()};
 const move=index=>{position=Math.max(0,Math.min(3,index));stop()};
 scrub.addEventListener('input',()=>move(Number(scrub.value)));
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
