'use strict';
const byId = id => document.getElementById(id);
const modes = ['direct','http','reference','hold'];
const colours = ['#146698','#178e91','#875b25','#8b506b'];
let report = null;
const svgNS = 'http://www.w3.org/2000/svg';
function shape(tag, attrs, text) {
  const el = document.createElementNS(svgNS, tag);
  for (const [k,v] of Object.entries(attrs)) el.setAttribute(k,String(v));
  if (text !== undefined) el.textContent = text;
  byId('plot').append(el);
}
function plot() {
  if (!report) return;
  const i = Number(byId('episode').value);
  const rows = modes.map(m => report.comparisons[m].results[i]);
  const end = Math.max(.01,...rows.flatMap(r => r.trace.map(t => t.time_s)));
  const x = t => 55 + 560*t/end;
  const y = p => 120 - 95*p/.35;
  byId('plot').replaceChildren();
  for (const p of [-.35,0,.35]) {
    shape('line',{x1:55,x2:615,y1:y(p),y2:y(p),stroke:'#dbe6ef'});
    shape('text',{x:4,y:y(p)+4,'font-size':12},p.toFixed(2));
  }
  shape('line',{x1:55,x2:615,y1:y(rows[0].target_m),y2:y(rows[0].target_m),stroke:'#333','stroke-dasharray':'5 5'});
  rows.forEach((r,j) => {
    const points = [[0,r.initial_position_m],...r.trace.map(t=>[t.time_s,t.position_m])];
    shape('polyline',{points:points.map(([t,p])=>x(t)+','+y(p)).join(' '),fill:'none',stroke:colours[j],'stroke-width':2,'stroke-dasharray':j===1?'4 3':'none'});
    shape('text',{x:55+j*140,y:245,fill:colours[j],'font-size':13},modes[j]);
  });
  shape('text',{x:55,y:15,'font-size':12},'Position (m); dashed horizontal = target');
  shape('text',{x:55,y:230,'font-size':12},'0 s');
  shape('text',{x:565,y:230,'font-size':12},end.toFixed(2)+' s');
  byId('trace').textContent = JSON.stringify(Object.fromEntries(modes.map((m,j)=>[m,rows[j]])),null,2);
}
byId('episode').addEventListener('change',plot);
byId('experiment').addEventListener('submit',async event=>{
  event.preventDefault();
  byId('run').disabled=true;
  byId('download').disabled=true;
  byId('episode').disabled=true;
  byId('metrics').hidden=true;
  byId('plot').replaceChildren();
  byId('trace').textContent='Waiting for measured results.';
  report=null;
  byId('status').textContent='Training and evaluating four modes locally…';
  try {
    const response=await fetch('/api/lab09/compare',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({seed:Number(byId('seed').value),episodes:Number(byId('episodes').value),training_episodes:Number(byId('training').value)})});
    const data=await response.json();
    if(!response.ok) throw new Error(typeof data.detail==='string'?data.detail:JSON.stringify(data.detail));
    report=data;
    const body=byId('metrics').querySelector('tbody');
    body.replaceChildren();
    for(const m of modes){
      const v=data.comparisons[m],tr=document.createElement('tr');
      for(const value of [m,(100*v.success_rate).toFixed(1)+'%',v.mean_final_error_m.toFixed(4),v.mean_inference_ms?.toFixed(3)??'n/a',v.p95_inference_ms?.toFixed(3)??'n/a']){
        const td=document.createElement('td');td.textContent=value;tr.append(td);
      }
      body.append(tr);
    }
    byId('episode').replaceChildren(...data.test_seeds.map((s,i)=>new Option('Seed '+s,String(i))));
    byId('metrics').hidden=false;
    byId('episode').disabled=false;
    byId('download').disabled=false;
    byId('status').textContent='Direct/HTTP matching traces: '+data.direct_http_trace_equal.filter(Boolean).length+'/'+data.episodes+'. Timing excludes physics.';
    plot();
  } catch(error) {
    report=null;
    byId('metrics').hidden=true;
    byId('download').disabled=true;
    byId('episode').disabled=true;
    byId('plot').replaceChildren();
    byId('status').textContent='Experiment failed: '+error.message;
    byId('trace').textContent='No valid result.';
  } finally {byId('run').disabled=false;}
});
byId('download').addEventListener('click',()=>{
  if(!report)return;
  const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}));
  const a=document.createElement('a');a.href=url;a.download='lab09-paired.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});
