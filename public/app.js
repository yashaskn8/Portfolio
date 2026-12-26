"use strict";
// Features initialize individually; their controls remain hidden until ready.
const reveal=el=>{if(el)el.hidden=false};
const theme=document.getElementById('theme');
if(theme && typeof matchMedia==='function'){
 try{
  const media=matchMedia('(prefers-color-scheme: dark)');
  const readSaved=()=>{try{const t=localStorage.getItem('portfolio-theme');if(t==='light'||t==='dark'){if(document.documentElement.dataset.theme!==t)document.documentElement.dataset.theme=t;}else if(document.documentElement.dataset.theme)delete document.documentElement.dataset.theme;}catch{}};
  readSaved();
  const current=()=>document.documentElement.dataset.theme || (media.matches?'dark':'light');
  const sync=()=>{const dark=current()==='dark',label=dark?'Light mode':'Dark mode',aria=dark?'Switch to light mode':'Switch to dark mode';if(theme.textContent!==label)theme.textContent=label;if(theme.getAttribute('aria-label')!==aria)theme.setAttribute('aria-label',aria)};
  theme.addEventListener('click',()=>{const next=current()==='dark'?'light':'dark';document.documentElement.dataset.theme=next;try{localStorage.setItem('portfolio-theme',next)}catch{}sync()});
  if(typeof media.addEventListener==='function')media.addEventListener('change',sync);
  window.addEventListener('storage',e=>{try{if(e.storageArea===localStorage&&(e.key==='portfolio-theme'||e.key===null)){readSaved();sync()}}catch{}});
  window.addEventListener('pageshow',e=>{if(e.persisted){readSaved();sync()}});
  sync();reveal(theme);
 }catch{/* Static content remains available; leave unsupported theme control hidden. */}
}
const filter=document.getElementById('filter');
if(filter){
 const sync=()=>{let count=0;document.querySelectorAll('#benchmarks tr[data-kind]').forEach(row=>{const hidden=filter.value!=='all'&&row.dataset.kind!==filter.value;if(row.hidden!==hidden)row.hidden=hidden;if(!hidden)count++});const status=document.getElementById('filter-status');const text=count+(count===1?' measurement shown':' measurements shown');if(status.textContent!==text)status.textContent=text};
 let effects=[],pref;try{pref=matchMedia('(prefers-reduced-motion: reduce)')}catch{}
 const cancel=()=>{effects.forEach(a=>a.cancel());effects=[]};
 filter.addEventListener('change',()=>{cancel();sync();if(!pref||pref.matches||document.hidden)return;
  for(const bar of document.querySelectorAll('#benchmarks tr:not([hidden]) .bar span'))if(bar.animate)effects.push(bar.animate([{transform:'scaleX(.88)',opacity:.7},{transform:'scaleX(1)',opacity:1}],{duration:240,easing:'ease-out'}));
 });
 document.addEventListener('visibilitychange',()=>{if(document.hidden)cancel()});window.addEventListener('pagehide',cancel);pref?.addEventListener?.('change',cancel);
 window.addEventListener('pageshow',sync);sync();reveal(filter.closest('.js-only'));
}
const search=document.getElementById('search');
if(search){
 const update=()=>{
  const terms=search.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
  let count=0;
  document.querySelectorAll('#search-results [data-search]').forEach(item=>{const indexed=item.dataset.search.toLowerCase();const hidden=!terms.every(term=>indexed.includes(term));if(item.hidden!==hidden)item.hidden=hidden;if(!hidden)count++});
  const status=document.getElementById('search-status');
  const message=count===0?'0 results. Try fewer or different words, or clear the search.':count+(count===1?' result':' results');
  if(status.textContent!==message)status.textContent=message;
 };
 search.addEventListener('input',update);
 document.getElementById('search-clear').addEventListener('click',()=>{search.value='';update();search.focus()});
 window.addEventListener('pageshow',update);update();reveal(document.getElementById('search-controls'));
}
let copyEpoch=0;
const clearCopy=()=>{copyEpoch++;const status=document.querySelector('#demo .copy-status');if(status&&status.textContent)status.textContent=''};
const toy=document.getElementById('toy-input');
if(toy){
 const operator=document.getElementById('toy-operator'),withheld=document.getElementById('toy-contract');
 const payloads={old:{quantity:2},new:{units:2},both:{quantity:2,units:2},neither:{note:'gift'}};
 const requiredKeys={before:'quantity',after:'units'};
 const setText=(key,value)=>{const el=document.getElementById('toy-'+key),text=String(value);if(el.textContent!==text)el.textContent=text};
 const reference=document.getElementById('toy-reference');
 const update=(event)=>{clearCopy();const payload=payloads[toy.value],required=requiredKeys[operator.value];const keys=Object.keys(payload).join(', '),known=Object.hasOwn(payload,required);
 setText('payload-code',JSON.stringify(payload));setText('operator-code',withheld.checked?'Not provided':required);
 setText('observed',keys);setText('expected',withheld.checked?'Not provided':required);
 if(reference.hidden!==withheld.checked)reference.hidden=withheld.checked;
 const verdict=withheld.checked?'Unknown':known?'Matches this contract':'Mismatch';setText('verdict',verdict);
 setText('membership',withheld.checked?'Not evaluated':required+(known?' present':' missing'));setText('unchecked',withheld.checked?'Not evaluated':Object.keys(payload).filter(key=>key!==required).join(', ')||'None');
 const before=Object.hasOwn(payload,requiredKeys.before),after=Object.hasOwn(payload,requiredKeys.after);
 const pair=withheld.checked?'Insufficient contract evidence; no paired conclusion.':before?(after?'Required-key match preserved.':'Required-key regression introduced for this request.'):(after?'Required-key mismatch resolved for this request.':'Existing required-key mismatch persists.');
 setText('pair-before',withheld.checked?'Unknown':before?'Matches this contract':'Mismatch');
 setText('pair-after',withheld.checked?'Unknown':after?'Matches this contract':'Mismatch');setText('pair-result',pair);
 const next=withheld.checked?'Obtain the interface specification before deciding whether the change altered compatibility.':before?(after?'Inspect field types, extra-field rules and runtime behavior separately.':'Review consumers that still send quantity and decide whether migration needs old-key compatibility.'):(after?'Check whether the revised caller must work with older deployed APIs.':'Investigate the missing key on the earlier revision before attributing a regression to this change.');setText('pair-next',next);
 setText('output',(withheld.checked?'UNKNOWN — without a behavior contract, request keys alone establish no mismatch.':`Request keys: ${keys}. Required key: ${required}. `+(known?'Matches this contract; no full runtime proof.':'Mismatch; inspect the client/API contract boundary.'))+' '+pair);
 document.dispatchEvent(new CustomEvent('repo-example-updated',{detail:{animate:event?.type==='change'}}));
 };
 [toy,operator,withheld].forEach(el=>el.addEventListener('change',update));
 window.addEventListener('pageshow',()=>{setTimeout(update,0)});update();reveal(toy.closest('.demo-controls'));
}
const missing=document.getElementById('toy-missing');
if(missing){
 const obs=document.getElementById('toy-observation'),comparison=document.getElementById('toy-comparison'),output=document.getElementById('toy-output');
 const update=()=>{clearCopy();if(obs.hidden!==missing.checked)obs.hidden=missing.checked;if(comparison.hidden===missing.checked)comparison.hidden=!missing.checked;const result=missing.checked?'P13 is a separate case: one analyzed observation, no ranked root, high uncertainty and abstention.':'P06 recorded prom-app-target first; controlled expected origin matched, uncertainty remained elevated.';if(output.textContent!==result)output.textContent=result};
 missing.addEventListener('change',update);window.addEventListener('pageshow',()=>{setTimeout(update,0)});update();document.querySelectorAll('#demo .js-only:not([data-copy])').forEach(reveal);
}
for(const b of document.querySelectorAll('[data-copy]')){
 b.addEventListener('click',async()=>{
  clearCopy();const epoch=copyEpoch,status=b.nextElementSibling;
  const snapshot=b.previousElementSibling.innerText;
  let message;
  try{await navigator.clipboard.writeText(snapshot);message='Copied.'}catch{message='Clipboard unavailable; select the text and copy.'}
  if(epoch===copyEpoch)status.textContent=message;
 });
 reveal(b);
}

// Native reading orientation.
{
 const index=document.querySelector('.case-index');
 if(index&&'IntersectionObserver' in window){
  const sections=[...index.querySelectorAll('a[href^="#"]')].map(a=>[a,document.getElementById(a.getAttribute('href').slice(1))]).filter(x=>x[1]);
  const visible=new Map();
  const observer=new IntersectionObserver(entries=>{
   for(const e of entries){if(e.isIntersecting)visible.set(e.target,e.boundingClientRect.top);else visible.delete(e.target)}
   const current=[...visible].sort((a,b)=>a[1]-b[1])[0]?.[0];
   for(const [a,target] of sections){if(target===current){if(a.getAttribute('aria-current')!=='location')a.setAttribute('aria-current','location')}else if(a.hasAttribute('aria-current'))a.removeAttribute('aria-current')}
  },{rootMargin:'-12% 0px -58% 0px'});
  sections.forEach(x=>observer.observe(x[1]));
 }
}
