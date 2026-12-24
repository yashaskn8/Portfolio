"use strict";
document.querySelectorAll('.js-only').forEach(e=>e.hidden=false);
const theme=document.getElementById('theme'), media=matchMedia('(prefers-color-scheme: dark)');
try{const t=localStorage.getItem('portfolio-theme');if(t==='light'||t==='dark')document.documentElement.dataset.theme=t;}catch{}
const current=()=>document.documentElement.dataset.theme || (media.matches?'dark':'light');
function sync(){theme.style.visibility="visible";theme.textContent=current()==='dark'?'Light mode':'Dark mode';theme.setAttribute('aria-label',current()==='dark'?'Switch to light mode':'Switch to dark mode')}
sync();media.addEventListener('change',sync);theme.addEventListener('click',()=>{const next=current()==='dark'?'light':'dark';document.documentElement.dataset.theme=next;try{localStorage.setItem('portfolio-theme',next)}catch{}sync()});
const filter=document.getElementById('filter');if(filter)filter.addEventListener('change',()=>{let count=0;document.querySelectorAll('[data-kind]').forEach(row=>{row.hidden=filter.value!=='all'&&row.dataset.kind!==filter.value;if(!row.hidden)count++});document.getElementById('filter-status').textContent=count+' measurements shown';});
const search=document.getElementById('search');if(search)search.addEventListener('input',()=>{let count=0;document.querySelectorAll('[data-search]').forEach(item=>{item.hidden=!item.dataset.search.toLowerCase().includes(search.value.trim().toLowerCase());if(!item.hidden)count++});document.getElementById('search-status').textContent=count+' results';});
const toy=document.getElementById('toy-input');
if(toy){
 const operator=document.getElementById('toy-operator'),withheld=document.getElementById('toy-contract');
 const pairs={odd:[2,3],even:[2,4],negative:[-2,-3],zero:[0,0]};
 const update=()=>{const [a,b]=pairs[toy.value];const expected=(a+b)/2;const actual=operator.value==='floor'?Math.floor(expected):expected;
 document.getElementById('toy-operator-code').textContent=operator.value==='floor'?'//':'/';
 document.getElementById('toy-observed').textContent=String(actual);
 document.getElementById('toy-expected').textContent=withheld.checked?'Not provided':String(expected);
 document.getElementById('toy-reference').hidden=withheld.checked;
 const verdict=withheld.checked?'Unknown':actual===expected?'Agrees on this input':'Mismatch';
 document.getElementById('toy-verdict').textContent=verdict;
 document.getElementById('toy-output').textContent=withheld.checked?'UNKNOWN — without a behavior contract, an output alone establishes no defect.':`Inputs ${a}, ${b}: expected ${expected}; toy output ${actual}. `+(actual===expected?'Agrees on this input; no universal proof.':'Mismatch; inspect the selected division operation.');
 };
 [toy,operator,withheld].forEach(el=>el.addEventListener('change',update));update();
}
const missing=document.getElementById('toy-missing');
if(missing){const update=()=>{document.getElementById('toy-observation').hidden=missing.checked;document.getElementById('toy-output').textContent=missing.checked?'Dependency observation missing. Upstream latency alone does not resolve origin; preserve uncertainty.':'Database error precedes propagated latency. It is a plausible contributor; verify dependency signals and alternative hypotheses.';};missing.addEventListener('change',update);update();}
for(const b of document.querySelectorAll('[data-copy]'))b.addEventListener('click',async()=>{const status=b.nextElementSibling;try{await navigator.clipboard.writeText(b.previousElementSibling.innerText);status.textContent='Copied.'}catch{status.textContent='Clipboard unavailable; select the text and copy.'}});
