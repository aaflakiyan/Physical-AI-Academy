'use strict';
const get=id=>document.getElementById(id);
let report=null;
const ns='http://www.w3.org/2000/svg';
function draw(tag,attrs){const e=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,String(v));get('arm').append(e);}
function show(){
  const run=report.comparisons[get('mode').value], i=Math.min(Number(get('sample').value),run.trace.length-1);
  get('sample').max=run.trace.length-1;get('sample').value=i;
  const row=run.trace[i],o=row.observation,[a,b]=o.q_rad;
  const elbow=[.4*Math.cos(a),-.4*Math.sin(a)],tip=[o.tip_xy_m[0],-o.tip_xy_m[1]],target=[o.target_xy_m[0],-o.target_xy_m[1]];
  get('arm').replaceChildren();
  draw('line',{x1:-.75,y1:0,x2:.75,y2:0,stroke:'#d6e4ec','stroke-width':.005});draw('line',{x1:0,y1:-.75,x2:0,y2:.75,stroke:'#d6e4ec','stroke-width':.005});
  draw('circle',{cx:target[0],cy:target[1],r:.025,stroke:'#ba6b24','stroke-width':.008,fill:'none'});
  draw('polyline',{points:`0,0 ${elbow.join(',')} ${tip.join(',')}`,stroke:'#17699a','stroke-width':.025,fill:'none','stroke-linecap':'round','stroke-linejoin':'round'});
  draw('circle',{cx:tip[0],cy:tip[1],r:.018,fill:'#178c7d'});
  get('sampleinfo').textContent=`Decision ${i} · ${o.time_s.toFixed(3)} s · error ${(o.error_m*1000).toFixed(1)} mm`;
  get('packet').textContent=JSON.stringify(row,null,2);
}
get('mode').addEventListener('change',()=>{get('sample').value=0;show()});get('sample').addEventListener('input',show);
get('experiment').addEventListener('submit',async e=>{
  e.preventDefault();get('run').disabled=true;get('results').hidden=true;report=null;get('status').textContent='Running paired physics…';
  try{const r=await fetch('/api/lab10/compare',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({x:Number(get('x').value),y:Number(get('y').value),steps:Number(get('steps').value)})});const j=await r.json();if(!r.ok)throw Error(typeof j.detail==='string'?j.detail:JSON.stringify(j.detail));report=j;get('metrics').replaceChildren();for(const [mode,v] of Object.entries(j.comparisons)){const tr=document.createElement('tr');for(const val of [mode,v.success?'Yes':'No',(v.final_error_m*1000).toFixed(1),v.steps]){const td=document.createElement('td');td.textContent=val;tr.append(td)}get('metrics').append(tr)}get('rejection').textContent=`Wrong unit: ${j.wrong_unit.reason} · State unchanged: ${j.wrong_unit.state_unchanged}`;get('sample').value=0;show();get('results').hidden=false;get('status').textContent='Completed actual MuJoCo comparison.'}
  catch(err){get('status').textContent='Experiment failed: '+err.message}finally{get('run').disabled=false}
});
get('download').addEventListener('click',()=>{if(!report)return;const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='lab10-comparison.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)});
