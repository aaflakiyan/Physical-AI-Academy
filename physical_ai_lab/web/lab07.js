'use strict';
const el = id => document.getElementById(id);
let policy = null;
const buttons = [el('train'), el('test'), el('download')];
function busy(value) { buttons.forEach(b => { b.disabled = value; }); if (!value) { el('test').disabled = !policy; el('download').disabled = !policy; } }
async function post(url, payload) {
  const response = await fetch(url, {method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(payload)});
  const data = await response.json();
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail));
  return data;
}
function showResults(data) {
  const names = [['q_learning','Trained Q-learning'], ['untrained_random','Untrained random'], ['proportional_controller','Classical P controller']];
  el('results').replaceChildren();
  names.forEach(([id, name]) => {
    const value = data.paired_baselines[id];
    const row = document.createElement('tr');
    [name, `${(100*value.success_rate).toFixed(1)}%`, `${(1000*value.mean_final_error_m).toFixed(1)} mm`].forEach(text => { const cell = document.createElement('td'); cell.textContent = text; row.append(cell); });
    el('results').append(row);
  });
}
function drawCurve(points) {
  const svg = el('curve'); svg.replaceChildren();
  const ns='http://www.w3.org/2000/svg';
  const mk=(tag, attrs, txt)=>{ const e=document.createElementNS(ns,tag); for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);if(txt)e.textContent=txt;svg.append(e);return e; };
  for (let i=0;i<=4;i++) { const y=226-184*i/4;mk('line',{x1:60,x2:655,y1:y,y2:y,stroke:'#dae3ee'});mk('text',{x:18,y:y+5,fill:'#4f6174','font-size':12},`${i*25}%`); }
  const max=Math.max(1,points.at(-1).episode);
  const coords=points.map(d=>`${(60+595*d.episode/max).toFixed(2)},${(226-184*d.success_rate_last_100).toFixed(2)}`).join(' ');
  mk('polyline',{points:coords,fill:'none',stroke:'#187fa6','stroke-width':3,'stroke-linejoin':'round'});
  mk('text',{x:560,y:248,fill:'#4f6174','font-size':12},`Episode ${max}`);
}
function params(){return {episodes:Number(el('episodes').value),seed:Number(el('seed').value),evaluation_episodes:Number(el('evalCount').value)};}
el('train').addEventListener('click',async()=>{
  busy(true);el('status').textContent='Training MuJoCo policy and evaluating held-out episodes…';
  try{const data=await post('/api/lab07/train',params());policy=await (await fetch('/api/lab07/policy')).json();showResults(data);drawCurve(data.learning_curve);el('status').textContent=`Trained for ${data.training_episodes} episodes. Results below use ${data.held_out_episode_count} unseen starting states and goals.`;}
  catch(e){el('status').textContent=`Training failed: ${e.message}`;}finally{busy(false);}
});
el('test').addEventListener('click',async()=>{
  busy(true);el('status').textContent='Evaluating the existing policy on different held-out seeds…';
  try{const p=params();const data=await post('/api/lab07/evaluate',{seed:p.seed+1,episodes:p.evaluation_episodes});showResults(data);el('status').textContent=`Evaluated with test seed ${p.seed+1}, not used for training.`;}
  catch(e){el('status').textContent=e.message;}finally{busy(false);}
});
el('download').addEventListener('click',()=>{
  if(!policy)return;
  const url=URL.createObjectURL(new Blob([JSON.stringify(policy,null,2)],{type:'application/json'}));
  const a=document.createElement('a');a.href=url;a.download='lab07-q-policy.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});
