// Consume the displayed teaching state; no engine execution.
{
const studio=document.getElementById('repo-studio');
if(studio){
 const get=id=>document.getElementById(id);
 const stages=[...studio.querySelectorAll('input[name="repo-stage"]')];
 let sig='',phase='b',onscreen=false;
 const sync=(animate=false)=>{
  const withheld=get('toy-contract').checked,keys=get('toy-observed').textContent,required=get('toy-expected').textContent,verdict=get('toy-verdict').textContent;
  const stage=stages.find(el=>el.checked)?.value||'inputs';
  const revision=get('toy-operator').value==='before'?'Before rename':'After rename';
  const descriptions={
   inputs:['Inspect request shape',`Keys supplied by the client: ${keys}.`],
   operator:['Inspect API revision',withheld?`${revision}. Requirement withheld from verdict.`:`${revision} requires ${required}.`],
   contract:['Establish expected behavior',withheld?'Contract withheld from verdict. Reference values remain in page source.':`The selected API contract requires one key: ${required}.`],
   compare:['Compare and localize',withheld?'Unknown: request keys alone cannot establish a mismatch.':verdict==='Matches this contract'?`Required key ${required} is present; this is a shape check, not full runtime proof.`:`Missing required key ${required} at the client/API boundary.`]
  };
  const outcome=withheld?'unknown':verdict==='Matches this contract'?'match':'mismatch';
  if(studio.dataset.stage!==stage)studio.dataset.stage=stage;if(studio.dataset.outcome!==outcome)studio.dataset.outcome=outcome;
  for(const [id,value] of [['trace-request',keys],['trace-contract',withheld?'Not provided':required],['trace-verdict',withheld?'Unknown':outcome==='match'?'Key present':'Missing key']]){const e=get(id);if(e.textContent!==value)e.textContent=value;}
  for(const [id,value] of [['repo-map-key',keys.includes(',')?'Both keys':keys||'None'],['repo-map-required',withheld?'Withheld':required],['repo-map-result',stage!=='compare'?'Pending':withheld?'Unknown':outcome==='match'?'Key present':'Missing key']]){const e=get(id);if(e.textContent!==value)e.textContent=value;}
  const [title,body]=descriptions[stage];if(get('repo-stage-title').textContent!==title)get('repo-stage-title').textContent=title;
  if(get('repo-stage-description').textContent!==body)get('repo-stage-description').textContent=body;
  const next=[stage,keys,required,outcome].join('|');if(sig!==next){if(sig&&animate&&stage==='compare'&&outcome!=='unknown'&&onscreen&&pref&&!pref.matches&&!document.hidden){phase=phase==='a'?'b':'a';studio.dataset.tracePulse=phase}else delete studio.dataset.tracePulse;sig=next}
 };
 const toggle=get('repo-tour-toggle'),reset=get('repo-tour-reset'),status=get('repo-tour-status');
 let pref=null;try{if(typeof matchMedia==='function')pref=matchMedia('(prefers-reduced-motion: reduce)')}catch{}
 let timer=null,finished=false;
 const current=()=>Math.max(0,stages.findIndex(el=>el.checked));
 const reflect=()=>{const playing=timer!==null;studio.dataset.play=playing?'on':'off';const disabled=!!(pref&&pref.matches);const label=disabled?'Motion disabled':playing?'Pause walkthrough':finished?'Replay walkthrough':'Play walkthrough';if(toggle.textContent!==label)toggle.textContent=label;if(toggle.getAttribute('aria-disabled')!==String(disabled))toggle.setAttribute('aria-disabled',String(disabled));const msg='Step '+(current()+1)+' of 4. '+(disabled?'Motion disabled; choose a stage manually.':playing?'Playing.':finished?'Complete.':current()===0?'Ready.':'Paused.');if(status.textContent!==msg)status.textContent=msg;const announcement=msg+" "+get("repo-stage-description").textContent,region=get("repo-tour-announcement");if(region.textContent!==announcement)region.textContent=announcement;};
 const stop=(clearVisual=true)=>{if(timer!==null){clearInterval(timer);timer=null}if(clearVisual)delete studio.dataset.tracePulse;reflect()};
 const select=i=>{stages[i].checked=true;sync(true);reflect()};
 toggle.addEventListener('click',()=>{if(pref?.matches)return;if(timer!==null){stop();return}if(current()===3)select(0);finished=false;timer=setInterval(()=>{const n=current()+1;if(n>=3){clearInterval(timer);timer=null;finished=true;select(3)}else select(n)},1500);reflect()});
 reset.addEventListener('click',()=>{finished=false;stop();select(0)});
 stages.forEach(el=>el.addEventListener('change',()=>{finished=false;sync(true);stop(false)}));
 document.addEventListener('repo-example-updated',e=>{finished=false;sync(e.detail?.animate===true);stop(false)});
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});window.addEventListener('pagehide',stop);
 if(pref?.addEventListener)pref.addEventListener('change',stop);
 if('IntersectionObserver' in window)new IntersectionObserver(entries=>{onscreen=entries.some(e=>e.isIntersecting);if(!onscreen)stop()}).observe(studio);
 studio.addEventListener('focusin',e=>{if(e.target!==toggle&&timer!==null)stop()});
 sync();reflect();studio.hidden=false;studio.parentElement.classList.add('is-ready');
}
}
