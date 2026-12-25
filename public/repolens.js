// Consume the displayed teaching state; no engine execution.
{
const studio=document.getElementById('repo-studio');
if(studio){
 const get=id=>document.getElementById(id);
 const stages=[...studio.querySelectorAll('input[name="repo-stage"]')];
 const sync=()=>{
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
  const [title,body]=descriptions[stage];if(get('repo-stage-title').textContent!==title)get('repo-stage-title').textContent=title;
  if(get('repo-stage-description').textContent!==body)get('repo-stage-description').textContent=body;
 };
 stages.forEach(el=>el.addEventListener('change',sync));document.addEventListener('repo-example-updated',sync);sync();studio.hidden=false;studio.parentElement.classList.add('is-ready');
}
}
