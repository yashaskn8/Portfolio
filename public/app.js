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
 const sync=()=>{let count=0;document.querySelectorAll('#benchmarks tr[data-kind]').forEach(row=>{row.hidden=filter.value!=='all'&&row.dataset.kind!==filter.value;if(!row.hidden)count++});const status=document.getElementById('filter-status');const text=count+(count===1?' measurement shown':' measurements shown');if(status.textContent!==text)status.textContent=text};
 filter.addEventListener('change',sync);window.addEventListener('pageshow',sync);sync();reveal(filter.closest('.js-only'));
}
const search=document.getElementById('search');
if(search){
 const update=()=>{
  const terms=search.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
  let count=0;
  document.querySelectorAll('#search-results [data-search]').forEach(item=>{const indexed=item.dataset.search.toLowerCase();item.hidden=!terms.every(term=>indexed.includes(term));if(!item.hidden)count++});
  const status=document.getElementById('search-status');
  const message=count===0?'0 results. Try fewer or different words, or clear the search.':count+(count===1?' result':' results');
  if(status.textContent!==message)status.textContent=message;
 };
 search.addEventListener('input',update);
 document.getElementById('search-clear').addEventListener('click',()=>{search.value='';update();search.focus()});
 window.addEventListener('pageshow',update);update();reveal(document.getElementById('search-controls'));
}
let copyEpoch=0;
const clearCopy=()=>{copyEpoch++;const status=document.querySelector('#demo .copy-status');if(status)status.textContent=''};
const toy=document.getElementById('toy-input');
if(toy){
 const operator=document.getElementById('toy-operator'),withheld=document.getElementById('toy-contract');
 const pairs={odd:[2,3],even:[2,4],negative:[-2,-3],zero:[0,0]};
 const setText=(key,value)=>{const el=document.getElementById('toy-'+key),text=String(value);if(el.textContent!==text)el.textContent=text};
 const reference=document.getElementById('toy-reference');
 const update=()=>{clearCopy();const [a,b]=pairs[toy.value];const expected=(a+b)/2;const actual=operator.value==='floor'?Math.floor(expected):expected;
 setText('operator-code',operator.value==='floor'?'//':'/');
 setText('observed',actual);
 setText('expected',withheld.checked?'Not provided':expected);
 if(reference.hidden!==withheld.checked)reference.hidden=withheld.checked;
 const verdict=withheld.checked?'Unknown':actual===expected?'Agrees on this input':'Mismatch';
 setText('verdict',verdict);
 setText('output',withheld.checked?'UNKNOWN — without a behavior contract, an output alone establishes no defect.':`Inputs ${a}, ${b}: expected ${expected}; toy output ${actual}. `+(actual===expected?'Agrees on this input; no universal proof.':'Mismatch; inspect the selected division operation.'));
 document.dispatchEvent(new Event('repo-example-updated'));
 };
 [toy,operator,withheld].forEach(el=>el.addEventListener('change',update));
 // History traversal may restore form values after pageshow; derive from the restored controls.
 window.addEventListener('pageshow',()=>{setTimeout(update,0)});update();reveal(toy.closest('.demo-controls'));
}
const missing=document.getElementById('toy-missing');
if(missing){
 const update=()=>{clearCopy();document.getElementById('toy-observation').hidden=missing.checked;document.getElementById('toy-output').textContent=missing.checked?'Dependency observation missing. Upstream latency alone does not resolve origin; preserve uncertainty.':'Database error precedes propagated latency. It is a plausible contributor; verify dependency signals and alternative hypotheses.'};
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
