// The inspector consumes the actual fixed teaching demo state; no engine execution.
{
const studio=document.getElementById('repo-studio');
if(studio){
 const get=id=>document.getElementById(id);
 const stages=[...studio.querySelectorAll('input[name="repo-stage"]')];
 const pairs={odd:[2,3],even:[2,4],negative:[-2,-3],zero:[0,0]};
 const sync=()=>{
  const [a,b]=pairs[get('toy-input').value], floor=get('toy-operator').value==='floor', withheld=get('toy-contract').checked;
  const actual=get('toy-observed').textContent, expected=get('toy-expected').textContent;
  const stage=stages.find(el=>el.checked)?.value||'inputs';
  const descriptions={
   inputs:['Select fixed inputs',`Arguments: ${a}, ${b}. Sum: ${a+b}. Four fixed pairs, not a repository scan.`],
   operator:['Inspect the operator',`${floor?'Floor division //':'True division /'} gives the displayed toy output ${actual}.`],
   contract:['Establish expected behavior',withheld?'Contract withheld from verdict. Reference values remain in page source.':`The arithmetic mean contract gives expected value ${expected}.`],
   compare:['Compare and localize',withheld?'Unknown: a value alone cannot establish a mismatch.':actual===expected?'Agrees on this input. Agreement alone does not prove all inputs.':`Mismatch (${actual} versus ${expected}); inspect the selected division operation.`]
  };
  const [title,body]=descriptions[stage];if(get('repo-stage-title').textContent!==title)get('repo-stage-title').textContent=title;
  if(get('repo-stage-description').textContent!==body)get('repo-stage-description').textContent=body;
 };
 stages.forEach(el=>el.addEventListener('change',sync));document.addEventListener('repo-example-updated',sync);
 // app.js refreshes the toy state on history traversal and emits repo-example-updated.
 sync();studio.hidden=false;studio.parentElement.classList.add('is-ready');
}
}
