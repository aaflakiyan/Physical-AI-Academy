'use strict';
const el=id=>document.getElementById(id);
const base={schema:'physical-ai-academy.action.v1',robot:'mujoco_rail_v1',frame:'rail_base',
    action_kind:'relative_position',unit:'m',based_on_time_s:0,control_period_s:0.07,
    provider:'lesson_example_not_a_vla',actions:[0.045]};
async function post(path,data){const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
 const obj=await r.json();if(!r.ok)throw Error(typeof obj.detail==='string'?obj.detail:JSON.stringify(obj.detail));return obj;}
function candidate(){const p=structuredClone(base);switch(el('fault').value){case 'unit':p.unit='mm';p.actions=[45];break;case 'frame':p.frame='camera';break;
 case 'stale':p.based_on_time_s=-0.07;break;case 'oversize':p.actions=[0.45];break;case 'rate':p.control_period_s=0.01;break;
 case 'nan':p.actions=[null];break;case 'horizon':p.actions=Array(7).fill(0.045);break;}return p;}
el('validate').addEventListener('click',async()=>{const p=candidate();el('actionJson').textContent=JSON.stringify(p,null,2);const out=el('validResult');out.className='result';out.textContent='Checking contract…';
 try{const r=await post('/api/lab08/validate',{candidate:p});out.className='result '+(r.accepted?'pass':'fail');out.textContent=r.accepted?`Accepted: ${r.actions.length} bounded simulated action(s). No physics executed.`:`Rejected: ${r.reason}`;}
 catch(e){out.className='result fail';out.textContent=e.message;}});
function draw(trace){const svg=el('railPlot');svg.replaceChildren();const ns='http://www.w3.org/2000/svg';
 const add=(tag,attrs,text)=>{const node=document.createElementNS(ns,tag);Object.entries(attrs).forEach(([k,v])=>node.setAttribute(k,v));if(text!==undefined)node.textContent=text;svg.appendChild(node);return node;};
 add('rect',{x:14,y:12,width:612,height:200,rx:12,fill:'#f1f7fa'});
 for(const position of [-.3,0,.3]){const x=36+(position+.35)/.7*560;add('line',{x1:x,x2:x,y1:32,y2:192,stroke:'#d1dfea','stroke-width':1});add('text',{x:x-18,y:207,fill:'#45617b','font-size':12},`${(position*100).toFixed(0)} cm`);}
 const x=p=>36+(p+.35)/.7*560;const time=t=>38+t*145;const goal=x(trace[0].target_m);
 add('line',{x1:goal,x2:goal,y1:29,y2:178,stroke:'#e77d58','stroke-width':2,'stroke-dasharray':'6 6'});
 const points=trace.map((d,i)=>`${x(d.position_m)},${177-i/Math.max(1,trace.length-1)*130}`).join(' ');
 add('polyline',{points,fill:'none',stroke:'#167db3','stroke-width':3,'stroke-linejoin':'round'});
 add('circle',{cx:x(trace.at(-1).position_m),cy:47,r:6,fill:'#167db3'});add('text',{x:36,y:23,fill:'#546d81','font-size':12},'X coordinate (horizontal); decisions progress upwards');}
el('run').addEventListener('click',async()=>{const b=el('run'),out=el('physicsResult');b.disabled=true;out.className='result';out.textContent='Running real MuJoCo integration steps…';try{
 const r=await post('/api/lab08/demo',{mode:el('mode').value,seed:42,start_m:-0.20,target_m:0.20});draw(r.trace);
 out.className='result '+(r.success?'pass':'fail');out.textContent=`${r.mode} · ${r.success?'Reached target':'Did not reach target'} · final error ${(r.final_error_m*1000).toFixed(1)} mm after ${r.decision_steps} decisions. Scripted policy, not a VLA.`;
 }catch(e){out.className='result fail';out.textContent=`Unable to execute simulation: ${e.message}`;}finally{b.disabled=false;}});

el('chunkRun').addEventListener('click',async()=>{
 const button=el('chunkRun'),status=el('chunkStatus');
 button.disabled=true;status.className='result';status.textContent='Running paired MuJoCo experiments…';
 el('chunkMetrics').textContent='';el('chunkTrace').textContent='';
 try{
  const start=el('chunkStart'),goal=el('chunkGoal');
  if(!start.value||!goal.value||!start.checkValidity()||!goal.checkValidity())throw Error('Enter start and goal between −0.25 and +0.25 m.');
  const r=await post('/api/lab08/chunks',{horizon:Number(el('chunkHorizon').value),start_m:Number(start.value),target_m:Number(goal.value),steps:20,seed:42});
  el('chunkMetrics').textContent=Object.entries(r.runs).map(([mode,v])=>mode+': '+(v.success?'success':'not reached')+' | error '+(v.final_error_m*1000).toFixed(1)+' mm | policy calls '+v.policy_calls+' | decisions '+v.executed_decisions+' | simulated seconds '+v.simulated_duration_s.toFixed(3)).join('\n');
  el('chunkTrace').textContent=JSON.stringify(r,null,2);
  status.textContent='Measured results returned by MuJoCo. Compare policy calls and final error; fewer calls alone do not establish better control.';
 }catch(e){status.className='result fail';status.textContent=e.message;}finally{button.disabled=false;}
});
