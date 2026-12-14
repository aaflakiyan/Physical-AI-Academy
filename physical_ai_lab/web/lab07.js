'use strict';
const el = id => document.getElementById(id);
let policy = null, rollouts = null, evaluationSeed = null;
const buttons = [el('train'), el('test'), el('download'), el('roll')];
function busy(value) { buttons.forEach(b => { b.disabled = value; }); if (!value) { el('test').disabled = !policy; el('download').disabled = !policy; el('roll').disabled = !policy; el('frame').disabled = !rollouts; } }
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
function params(){return {episodes:Number(el('episodes').value),seed:Number(el('seed').value),evaluation_episodes:Number(el('evalCount').value),alpha:Number(el('alpha').value),gamma:Number(el('gamma').value),epsilon_initial:Number(el('eps').value),epsilon_floor:Number(el('floor').value),distance_weight:Number(el('distanceWeight').value),success_bonus:Number(el('successBonus').value)};}
el('train').addEventListener('click',async()=>{
  busy(true);el('status').textContent='Training MuJoCo policy and evaluating held-out episodes…';
  try{const data=await post('/api/lab07/train',params());policy=null;rollouts=null;clearFrame();el('trajectory').replaceChildren();el('rollResults').replaceChildren();el('decision').disabled=true;el('transition').textContent='Run a new rollout.';const response=await fetch('/api/lab07/policy');if(!response.ok)throw Error('Could not retrieve trained policy');policy=await response.json();evaluationSeed=data.evaluation_seed;el('rewardContract').textContent='Active reward: '+data.reward_definition+'. Retrain to change it; evaluation uses the trained configuration.';showQ(data);showResults(data);drawCurve(data.learning_curve);el('status').textContent=`Trained for ${data.training_episodes} episodes. Results below use ${data.held_out_episode_count} unseen starting states and goals.`;}
  catch(e){el('status').textContent=`Training failed: ${e.message}`;}finally{busy(false);}
});
el('test').addEventListener('click',async()=>{
  busy(true);el('status').textContent='Evaluating the existing policy on different held-out seeds…';
  try{const p=params(), seed=Number(el('testSeed').value);if(seed===evaluationSeed)throw Error('Choose a different evaluation seed for a fresh comparison.');const data=await post('/api/lab07/evaluate',{seed,episodes:p.evaluation_episodes});evaluationSeed=seed;showResults(data);el('status').textContent='Evaluated with held-out seed '+seed+'.';}
  catch(e){el('status').textContent=e.message;}finally{busy(false);}
});
el('download').addEventListener('click',()=>{
  if(!policy)return;
  const url=URL.createObjectURL(new Blob([JSON.stringify(policy,null,2)],{type:'application/json'}));
  const a=document.createElement('a');a.href=url;a.download='lab07-q-policy.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});

function showQ(data){
 const grid=el('qgrid');grid.replaceChildren();
 const cell=(label,highlight=false)=>{const e=document.createElement('span');e.textContent=label;if(highlight)e.style.background='#bce5cc';grid.append(e);};
 for(const h of ['Error interval (mm)','Left','Hold','Right'])cell(h);
 policy.qtable.forEach((row,i)=>{
  const edges=policy.error_bin_edges_m;
  cell((i? (edges[i-1]*1000).toFixed(0):'−∞')+' to '+(i<edges.length?(edges[i]*1000).toFixed(0):'+∞'));
  const best=[1,0,2].reduce((a,b)=>row[b]>row[a]?b:a);
  row.forEach((v,j)=>cell(v.toFixed(3)+' / '+data.state_action_visits[i][j],j===best));
 });
 el('coverage').textContent=(100*data.visited_fraction).toFixed(1)+'% of state-action cells visited. Values / visit counts; green = greedy choice.';
}
const modes=[['q_learning','Q-learning','#2864bf'],['untrained_random','Random','#b85c22'],['proportional_controller','Classical','#17804d'],['hold','Hold','#64748b']];
function drawRollouts(){
 const svg=el('trajectory');svg.replaceChildren();
 const add=(tag,attrs,label)=>{const e=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);if(label!==undefined)e.textContent=label;svg.append(e);};
 const rows=Object.values(rollouts.traces).flatMap(t=>t.rows);
 const end=Math.max(...rows.map(r=>r.time_s),rollouts.decision_period_s);
 const lo=Math.min(-.35,...rows.map(r=>r.position_m)),hi=Math.max(.35,...rows.map(r=>r.position_m));
 const x=t=>60+590*t/end,y=p=>220-190*(p-lo)/(hi-lo);
 for(let i=0;i<=4;i++){const p=lo+(hi-lo)*i/4;add('line',{x1:60,x2:650,y1:y(p),y2:y(p),stroke:'#dae3ee'});add('text',{x:4,y:y(p)+4,'font-size':12},p.toFixed(2));add('text',{x:x(end*i/4),y:240,'font-size':12,'text-anchor':'middle'},(end*i/4).toFixed(2));}
 add('text',{x:4,y:15,'font-size':12},'Position (m)');add('text',{x:570,y:255,'font-size':12},'Time (s)');
 add('line',{x1:60,x2:650,y1:y(rollouts.target_m),y2:y(rollouts.target_m),stroke:'#222','stroke-dasharray':'5 4'});
 for(const [id,,color] of modes)add('polyline',{points:rollouts.traces[id].rows.map(r=>x(r.time_s)+','+y(r.position_m)).join(' '),stroke:color,'stroke-width':2.5,fill:'none'});
 const row=rollouts.traces[el('mode').value].rows[Number(el('decision').value)];
 add('circle',{cx:x(row.time_s),cy:y(row.position_m),r:5,fill:'#111'});
}
let frameUrl=null;
function clearFrame(){if(frameUrl)URL.revokeObjectURL(frameUrl);frameUrl=null;el('nativeFrame').hidden=true;el('nativeFrame').removeAttribute('src');el('frameStatus').textContent='Render the selected decision.';}
function inspectDecision(reset=false){
 clearFrame();
 if(!rollouts)return;
 const rows=rollouts.traces[el('mode').value].rows;
 el('decision').max=rows.length-1;if(reset)el('decision').value=0;
 const i=Number(el('decision').value);
 el('transition').textContent=JSON.stringify({previous_state:i?rows[i-1]:null,measured_state:rows[i]},null,2);
 drawRollouts();
}
el('mode').onchange=()=>inspectDecision(true);
el('decision').oninput=()=>inspectDecision();
el('roll').onclick=async()=>{
 busy(true);el('rollStatus').textContent='Running four independent MuJoCo episodes…';
 try{
 rollouts=await post('/api/lab07/rollouts',{seed:Number(el('testSeed').value),start_m:Number(el('start').value),target_m:Number(el('goal').value)});
 el('rollResults').replaceChildren();
 for(const [id,name] of modes){const t=rollouts.traces[id],tr=document.createElement('tr');for(const v of [name,t.success?'Yes':'No',(1000*t.final_error_m).toFixed(1),t.return.toFixed(3)]){const td=document.createElement('td');td.textContent=v;tr.append(td);}el('rollResults').append(tr);}
 el('decision').disabled=false;inspectDecision(true);
 el('rollStatus').textContent='Measured physics traces; decision period '+rollouts.decision_period_s.toFixed(4)+' s.';
 }catch(e){el('rollStatus').textContent=e.message;}finally{busy(false);}
};

el('frame').onclick=async()=>{
 if(!rollouts)return;
 const rows=rollouts.traces[el('mode').value].rows;
 const index=Number(el('decision').value);
 const snapshot=rollouts;
 const mode=el('mode').value;
 clearFrame();el('frame').disabled=true;
 el('frameStatus').textContent='Recomputing recorded actions…';
 try{
  const response=await fetch('/api/lab07/frame.jpg',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({start_m:snapshot.start_m,target_m:snapshot.target_m,actions:rows.slice(1,index+1).map(r=>r.action)})});
  if(!response.ok){const error=await response.json();throw Error(JSON.stringify(error.detail));}
  const blob=await response.blob();
  if(blob.type!=='image/jpeg')throw Error('Expected native JPEG');
  if(rollouts!==snapshot||el('mode').value!==mode||Number(el('decision').value)!==index)return;
  frameUrl=URL.createObjectURL(blob);el('nativeFrame').src=frameUrl;el('nativeFrame').hidden=false;
  el('frameStatus').textContent='Native replay at '+rows[index].time_s.toFixed(3)+' s; orange marker is a visual goal annotation.';
 }catch(e){el('frameStatus').textContent=e.message;}finally{el('frame').disabled=!rollouts;}
};
