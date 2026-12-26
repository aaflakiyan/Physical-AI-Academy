'use strict';const $=q=>document.querySelector(q);let trained=false;
async function post(url,obj){const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(obj)});const val=await r.json();if(!r.ok)throw Error(val.detail||`HTTP ${r.status}`);return val;}
function bar(label,value,max,color){let pct=Math.max(0,Math.min(100,value/max*100));return `<div style="font-size:13px;margin:12px 0">${label} (${value.toFixed(3)} rad/s)<div style="height:14px;background:#e8eff5;border-radius:7px"><div style="height:14px;width:${pct}%;background:${color};border-radius:7px"></div></div></div>`;}
$('#train').onclick=async()=>{try{$('#status').textContent='Training a deterministic weighted nearest-neighbour student…';const data=await post('/api/lab04/train',{samples:+$('#samples').value,seed:42});trained=true;$('#train-count').textContent=data.training_samples;$('#test-count').textContent=data.held_out_samples;$('#mae').textContent=data.held_out_action_mae_rad_s.toFixed(4)+' rad/s';$('#baseline').textContent=data.zero_action_baseline_mae_rad_s.toFixed(4)+' rad/s';$('#chart').innerHTML=bar('Student',data.held_out_action_mae_rad_s,data.zero_action_baseline_mae_rad_s,'#438eab')+bar('Zero-action baseline',data.zero_action_baseline_mae_rad_s,data.zero_action_baseline_mae_rad_s,'#e19b68');$('#status').textContent=data.improves_on_zero_action?'The student beats the do-nothing baseline on held-out examples.':'The student does not beat the baseline. Try more demonstrations.';}catch(e){$('#status').textContent=e.message}};
$('#predict').onclick=async()=>{try{const d=await post('/api/lab04/predict',{q1:+$('#q1').value,q2:+$('#q2').value,x:+$('#x').value,y:+$('#y').value});const fmt=v=>v.map(x=>x.toFixed(3)).join(', ');$('#teacher').textContent=fmt(d.teacher_dq_rad_s);$('#student').textContent=fmt(d.student_dq_rad_s);$('#difference').textContent=d.action_error_rad_s.toFixed(3)+' rad/s';}catch(e){$('#status').textContent=e.message}};

let rolloutData=null;
const svgNS='http://www.w3.org/2000/svg';
function drawReplay(){
  if(!rolloutData)return;
  const svg=$('#rollout-view');svg.replaceChildren();
  const frame=Number($('#replay-frame').value);
  function el(tag,attrs,content){const node=document.createElementNS(svgNS,tag);for(const [k,v] of Object.entries(attrs))node.setAttribute(k,v);if(content)node.textContent=content;svg.append(node);}
  Object.entries(rolloutData).forEach(([name,trial],i)=>{
    const s=trial.trace[frame], cx=100+200*i,cy=118,scale=108;
    const pt=p=>[cx+scale*p[0],cy-scale*p[1]];
    const elbow=pt(s.elbow_xy_m),tip=pt(s.tip_xy_m),goal=pt(s.target_xy_m);
    el('text',{x:cx,y:22,'text-anchor':'middle',fill:'currentColor','font-size':14},name);
    el('circle',{cx:goal[0],cy:goal[1],r:5,fill:'#e19b68'});
    el('polyline',{points:[[cx,cy],elbow,tip].map(p=>p.join(',')).join(' '),stroke:'#438eab','stroke-width':7,fill:'none','stroke-linecap':'round'});
    for(const p of [[cx,cy],elbow,tip])el('circle',{cx:p[0],cy:p[1],r:4,fill:'#334155'});
    el('text',{x:cx,y:205,'text-anchor':'middle',fill:'currentColor','font-size':12},s.error_m.toFixed(3)+' m error');
  });
  $('#replay-time').textContent='Measured simulation time: '+rolloutData.teacher.trace[frame].time_s.toFixed(3)+' s';
}
$('#replay-frame').oninput=drawReplay;
$('#rollout').onclick=async()=>{
  const button=$('#rollout');button.disabled=true;rolloutData=null;
  $('#replay-frame').disabled=true;$('#rollout-results').replaceChildren();$('#rollout-view').replaceChildren();
  $('#replay-time').textContent='No measured frames yet.';
  $('#rollout-status').textContent='Running independent MuJoCo simulations…';
  try{
    const result=await post('/api/lab04/rollouts',{steps:+$('#rollout-steps').value,x:+$('#x').value,y:+$('#y').value});
    if(result.engine!=='mujoco')throw Error('No MuJoCo evidence returned');
    rolloutData=result.rollouts;
    for(const [name,trial] of Object.entries(rolloutData)){
      const tr=document.createElement('tr');
      for(const value of [name,trial.final_error_m.toFixed(4),trial.success?'Yes':'No']){
        const td=document.createElement('td');td.textContent=value;tr.append(td);
      }
      $('#rollout-results').append(tr);
    }
    const slider=$('#replay-frame');slider.max=rolloutData.teacher.trace.length-1;slider.value=slider.max;slider.disabled=false;drawReplay();
    $('#rollout-status').textContent='Trials completed. Compare final errors and scrub the measured states; a failed reach is a valid result.';
  }catch(e){$('#rollout-status').textContent=e.message;}finally{button.disabled=false;}
};
