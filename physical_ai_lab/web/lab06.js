'use strict';
const $=x=>document.querySelector(x);
let episode=null, originalReplay=null, controlReplay=null, busy=false, frameUrl=null;
const controls=['#replay','#download','#frame','#bad-time','#bad-units','#bad-action','#row-index'];
function syncControls(){for(const id of controls)$(id).disabled=busy||!episode;for(const id of ['#record','#nominal','#upload'])$(id).disabled=busy;}
async function request(url,obj,binary=false){
  const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(obj)});
  if(r.ok&&binary){const blob=await r.blob();if(blob.type!=='image/jpeg')throw Error('Backend did not return a native JPEG');return blob;}
  const v=await r.json();if(!r.ok)throw Error(typeof v.detail==='string'?v.detail:JSON.stringify(v.detail)||('HTTP '+r.status));return v;
}
async function run(status,job){if(busy)return;busy=true;syncControls();try{await job();}catch(e){$(status).textContent=e.message;}finally{busy=false;syncControls();}}
const args=()=>({object_x:Number($('#x').value),stride:Number($('#stride').value),close:$('#close').checked,lift:$('#lift').checked});
const mm=x=>(1000*x).toFixed(2)+' mm';
function clearFrame(){if(frameUrl)URL.revokeObjectURL(frameUrl);frameUrl=null;$('#native-frame').hidden=true;$('#native-frame').removeAttribute('src');$('#frame-empty').hidden=false;}
function rowIndex(){return Number($('#row-index').value);}
function inspectRow(){
  if(!episode)return;
  const i=rowIndex(),row=episode.rows[i];
  const t0=i?episode.rows[i-1].t_s:0;
  $('#row-label').textContent='Row '+(i+1)+' / '+episode.rows.length+' · '+row.stage+' · command interval '+t0.toFixed(5)+'–'+row.t_s.toFixed(5)+' s';
  $('#sample').textContent=JSON.stringify({schema_version:episode.schema_version,coordinate_frame:episode.coordinate_frame,units:episode.units,recorded:row,replayed:originalReplay?.trace?.[i]??null,open_jaw_control:controlReplay?.trace?.[i]??null},null,2);
  clearFrame();$('#frame-status').textContent='Render this row to recompute its native RGB frame.';
  plot();
}
function plot(){
  const layer=$('#plot');layer.replaceChildren();if(!episode)return;
  const ns='http://www.w3.org/2000/svg';
  const add=(tag,attrs,label)=>{const e=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);if(label!==undefined)e.textContent=label;layer.append(e);};
  const series=[[episode.rows,'#177b86'],[originalReplay?.trace,'#2864bf'],[controlReplay?.trace,'#b85c22']].filter(([rows])=>rows?.length);
  const tmax=episode.rows.at(-1).t_s;
  let ymin=0,ymax=.01;
  for(const [rows] of series)for(const row of rows){const y=row.observation.object_elevation_m;ymin=Math.min(ymin,y);ymax=Math.max(ymax,y);}
  const left=75,right=770,top=20,bottom=210;
  const x=t=>left+(right-left)*t/tmax,y=h=>bottom-(bottom-top)*(h-ymin)/(ymax-ymin);
  for(let j=0;j<=4;j++){const h=ymin+(ymax-ymin)*j/4;add('line',{x1:left,x2:right,y1:y(h),y2:y(h),stroke:'#c9d9e5'});add('text',{x:left-8,y:y(h)+4,'text-anchor':'end','font-size':12,fill:'#356075'},(h*1000).toFixed(1));}
  for(let j=0;j<=4;j++){const t=tmax*j/4;add('text',{x:x(t),y:230,'text-anchor':'middle','font-size':12,fill:'#356075'},t.toFixed(2));}
  add('text',{x:12,y:14,'font-size':12,fill:'#356075'},'Elevation (mm)');
  add('text',{x:740,y:246,'font-size':12,fill:'#356075'},'Time (s)');
  for(const [rows,color] of series){add('polyline',{points:rows.map(row=>x(row.t_s)+','+y(row.observation.object_elevation_m)).join(' '),stroke:color,'stroke-width':2.5,fill:'none','stroke-linejoin':'round'});}
  const row=episode.rows[rowIndex()];add('line',{x1:x(row.t_s),x2:x(row.t_s),y1:top,y2:bottom,stroke:'#64748b','stroke-dasharray':'4 4'});
  add('circle',{cx:x(row.t_s),cy:y(row.observation.object_elevation_m),r:4,fill:'#177b86'});
}
async function accept(candidate){
  const report=await request('/api/lab06/inspect',candidate);
  episode=candidate;originalReplay=controlReplay=null;
  const values={samples:report.samples,steps:report.physics_steps,dt:episode.physics_timestep_s+' s',duration:report.duration_s.toFixed(3)+' s',interval:report.min_interval_s.toFixed(3)+'–'+report.max_interval_s.toFixed(3)+' s',rate:report.mean_sample_rate_hz.toFixed(1)+' Hz',elevation:mm(report.max_sampled_elevation_m),contacts:(100*report.bilateral_contact_sample_fraction).toFixed(1)+'%',success:report.recorded_success?'Yes':'No',maxerror:'—',match:'—',divergence:'—'};
  for(const [id,value] of Object.entries(values))$('#'+id).textContent=value;
  $('#stages').replaceChildren();
  for(const [name,stage] of Object.entries(report.stages)){const tr=document.createElement('tr');for(const v of [name,stage.samples,stage.bilateral_contact_samples]){const td=document.createElement('td');td.textContent=v;tr.append(td);}$('#stages').append(tr);}
  $('#row-index').max=episode.rows.length-1;$('#row-index').value=0;
  $('#control-result').textContent='No control run yet.';inspectRow();
}
$('#record').onclick=()=>run('#status',async()=>{
  $('#status').textContent='Recording actual MuJoCo physics…';
  await accept(await request('/api/lab06/collect',args()));
  $('#status').textContent='Recording validated and saved in browser memory. Inspect, replay or download it.';
});
$('#nominal').onclick=()=>{$('#x').value=0;$('#stride').value=10;$('#close').checked=true;$('#lift').checked=true;};
$('#row-index').oninput=inspectRow;
$('#replay').onclick=()=>run('#status',async()=>{
  $('#status').textContent='Replaying original commands in a fresh MuJoCo simulation…';
  originalReplay=await request('/api/lab06/replay?trace=true',episode);
  $('#maxerror').textContent=mm(originalReplay.max_position_error_m);
  $('#match').textContent=originalReplay.outcome_agrees?'Yes':'No';
  $('#divergence').textContent=originalReplay.first_divergence?originalReplay.first_divergence.t_s.toFixed(5)+' s':'None';
  inspectRow();
  $('#status').textContent=originalReplay.within_tolerance&&originalReplay.outcome_agrees?'Replay agrees with the recording.':'Replay differs; inspect the first discrepancy and model configuration.';
});
function negative(kind){return run('#control-result',async()=>{
  $('#control-result').textContent='Running control on a copy…';
  const result=await request('/api/lab06/control?kind='+kind,episode);
  if(kind==='open_jaws'){
    controlReplay=result.replay;inspectRow();
    $('#control-result').textContent='Schema-valid altered commands. Max discrepancy '+mm(controlReplay.max_position_error_m)+', replay success '+(controlReplay.replayed_success?'yes':'no')+', outcome agreement '+(controlReplay.outcome_agrees?'yes':'no')+'. A failed original may also fail with open jaws.';
  }else $('#control-result').textContent=result.rejected?'Correctly rejected: '+result.reason:'Unexpected acceptance — investigate the validator.';
});}
$('#bad-time').onclick=()=>negative('timestamp');$('#bad-units').onclick=()=>negative('units');$('#bad-action').onclick=()=>negative('open_jaws');
$('#frame').onclick=()=>run('#frame-status',async()=>{
  clearFrame();$('#frame-status').textContent='Recomputing selected row and rendering actual MuJoCo pixels…';
  const blob=await request('/api/lab06/frame.jpg?index='+rowIndex(),episode,true);
  frameUrl=URL.createObjectURL(blob);$('#native-frame').src=frameUrl;$('#native-frame').hidden=false;$('#frame-empty').hidden=true;
  $('#frame-status').textContent='Native MuJoCo RGB of original command replay at '+episode.rows[rowIndex()].t_s.toFixed(5)+' s. Not a stored camera observation.';
});
$('#download').onclick=()=>{if(!episode)return;const blob=new Blob([JSON.stringify(episode,null,2)],{type:'application/json'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download='lab06-grasp-episode.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
$('#upload').onchange=()=>run('#status',async()=>{
  const file=$('#upload').files[0];if(!file)return;
  try{if(file.size>12*1024*1024)throw Error('Teaching episode must be under 12 MiB');
    const parsed=JSON.parse(await file.text());await accept(parsed.episode??parsed);$('#status').textContent='Imported episode passed schema validation. Replay to establish physics agreement.';
  }finally{$('#upload').value='';}
});
syncControls();
