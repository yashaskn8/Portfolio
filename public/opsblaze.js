{
const p=document.getElementById('ops-player');
if(p){
const mc=document.getElementById('toy-missing');
const get=id=>document.getElementById('ops-'+id);
const st=[...p.querySelectorAll('[data-ops-stage]')];
const pl=get('play'),pr=get('prev'),nx=get('next'),rst=get('reset');
const stt=get('play-state'),ct=get('stage-counter'),hd=get('stage-heading'),desc=get('stage-text'),stat=get('player-status');
let pos=0,tm=null,vo=null;const pf=window.matchMedia?.("(prefers-reduced-motion: reduce)");
const rows=()=>[
['P05 · Healthy','Five analyzed observations; no signals or ranked candidates in the healthy case.'],
mc.checked?['P13 · Missing telemetry','Separate recorded case: one analyzed observation and no detected signal.']:['P06 · Target unavailable','Five analyzed observations; the report records service_degradation.'],
mc.checked?['P13 · Abstained','No ranked root; high uncertainty. This is a separate observation set, not a rerun of P06.']:['P06 · Ranked origin','First candidate prom-app-target; elevated uncertainty. The expected controlled origin matched; a controlled restoration postcondition was verified. No effect was authorized.'],
['P07 · Healthy after restoration','Five analyzed observations; no signals or ranks. This recorded restoration belongs to P07, not P13.']
];
const rs=[[5,'No signals','Healthy'],[5,'Service degradation','Operational failure'],[5,'Service degradation','#1: prom-app-target'],[5,'No signals','Healthy after restoration']];
const cs=[rs[0],[1,'No signals','Insufficient evidence'],[1,'No ranked root','Abstained; high uncertainty'],rs[3]];
const sc=get('scrub'),mk=[...p.querySelectorAll('.ops-event-marks i')];
const u=(el,v)=>{if(el.textContent!==v)el.textContent=v};
const a=(el,k,v)=>{if(el.getAttribute(k)!==v)el.setAttribute(k,v)};
const d=()=>{
const md=mc.checked?"on":"off";if(p.dataset.compare!==md)p.dataset.compare=md;
st.forEach((b,i)=>{if(i===pos)a(b,'aria-current','step');else if(b.hasAttribute('aria-current'))b.removeAttribute('aria-current')});
u(get('stage-case'),mc.checked?'P13':'P06');u(get('stage-rank-case'),mc.checked?'P13':'P06');u(get('stage-observation'),mc.checked?'Telemetry gap':'Target down');u(get('stage-rank'),mc.checked?'Abstained':'Target first');
const [t,b]=rows()[pos];u(hd,t);u(desc,b);
const rc=pos===0?'P05':pos===3?'P07':mc.checked?'P13':'P06',r={P05:'L344-L367',P06:'L369-L397',P13:'L562-L584',P07:'L399-L422'}[rc],link=get('replay-source');a(link,'href',link.getAttribute('href').split('#')[0]+'#'+r);u(link,'Inspect recorded source row '+rc+' ↗');
const [n,ass,res]=(mc.checked?cs:rs)[pos];u(get('replay-count'),String(n));u(get('replay-assess'),ass);u(get('replay-result'),res);mk.forEach((m,i)=>{const on=i<n;if(m.hasAttribute('data-recorded')!==on)m.toggleAttribute('data-recorded',on)});if(sc.value!==String(pos))sc.value=String(pos);a(sc,'aria-valuetext',t);
u(ct,'SIGNAL '+String(pos+1).padStart(2,'0')+' / 04');
const run=tm!==null,red=!!pf?.matches;a(p,'data-pos',String(pos));a(p.querySelector('.ops-beacon'),'style','transform:translateX('+[0,138,276,0][pos]+'px)');a(p,'data-play',run&&!red?'on':'off');u(pl,red?'Manual steps':run?'Pause':'Play');a(pl,'aria-disabled',String(red));u(stt,run?'Playing':'Paused');
a(pr,'aria-disabled',String(pos===0));a(nx,'aria-disabled',String(pos===3));
u(stat,'Stage '+(pos+1)+' of 4. '+t+'. '+(red?'Reduced motion; inspect steps manually.':run?'Playing.':'Paused.'));
};
const x=()=>{if(tm!==null){clearInterval(tm);tm=null}vo?.disconnect();vo=null;d()};
const mv=i=>{pos=Math.max(0,Math.min(3,i));x()};
sc.addEventListener('input',()=>mv(Number(sc.value)));
pl.addEventListener('click',()=>{
if(pf?.matches)return;
if(tm!==null){x();return}
if(pos===3)pos=0;
tm=setInterval(()=>{pos++;if(pos===3){x()}else d()},2000);if("IntersectionObserver" in window){const ob=new IntersectionObserver(es=>{if(vo===ob&&tm!==null&&es.some(e=>!e.isIntersecting))x()});vo=ob;ob.observe(p)}d();
});
pr.addEventListener('click',()=>{if(pos>0)mv(pos-1)});
nx.addEventListener('click',()=>{if(pos<3)mv(pos+1)});
rst.addEventListener('click',()=>mv(0));
st.forEach((b,i)=>b.addEventListener('click',()=>mv(i)));
mc.addEventListener('change',x);pf?.addEventListener?.('change',x);
document.addEventListener('visibilitychange',()=>{if(document.hidden)x()});
window.addEventListener('pagehide',x);
window.addEventListener('pageshow',()=>setTimeout(d,0));
p.addEventListener('focusin',e=>{if(tm!==null&&e.target!==pl)x()});
d();p.hidden=false;
}
}
