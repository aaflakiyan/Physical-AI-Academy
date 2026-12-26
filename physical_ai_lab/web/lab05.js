'use strict';
const $=x=>document.querySelector(x);
const canvas=$('#scene');const ctx=canvas.getContext('2d');let state=null,busy=false;
async function request(path,data){const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});const v=await r.json();if(!r.ok)throw Error(v.detail||`HTTP ${r.status}`);return v;}
const xPx=x=>canvas.width/2+x*1250;
const zPx=z=>canvas.height-65-z*1100;
function rect(cx,cz,w,h,fill){ctx.fillStyle=fill;ctx.fillRect(xPx(cx-w/2),zPx(cz+h/2),w*1250,h*1100);}
function draw(s){
 if(!s)return;ctx.clearRect(0,0,canvas.width,canvas.height);
 ctx.strokeStyle='#b9cbd9';ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(0,zPx(0));ctx.lineTo(canvas.width,zPx(0));ctx.stroke();
 for(let i=-.25;i<=.25;i+=.05){ctx.strokeStyle='#e1ebf3';ctx.beginPath();ctx.moveTo(xPx(i),zPx(0));ctx.lineTo(xPx(i),10);ctx.stroke();}
 const x=s.object_xyz_m[0],z=s.object_xyz_m[2],lift=s.gripper_lift_m,left=s.jaw_closure_m[0],right=s.jaw_closure_m[1];
 rect(x,z,.054,.058,'#e48a51');ctx.fillStyle='#7b451f';ctx.font='16px system-ui';ctx.fillText('Free block',xPx(x)-42,zPx(z+.029)-11);
 rect(0,.23+lift,.22,.03,'#345678');
 rect(-.085+left,.075+lift,.020,.084,s.jaw_contacts[0]?'#0f8d89':'#5aaeb0');
 rect(.085-right,.075+lift,.020,.084,s.jaw_contacts[1]?'#0f8d89':'#5aaeb0');
 ctx.fillStyle='#24516d';ctx.font='14px system-ui';ctx.fillText('Measurements are from MuJoCo',20,28);
}
function show(s){state=s;draw(s);$('#height').textContent=(s.object_elevation_m*1000).toFixed(1)+' mm';$('#liftvalue').textContent=(s.gripper_lift_m*1000).toFixed(1)+' mm';$('#left').textContent=s.jaw_contacts[0]?'Yes':'No';$('#right').textContent=s.jaw_contacts[1]?'Yes':'No';$('#force-left').textContent=s.jaw_normal_forces_N[0].toFixed(2)+' N';$('#force-right').textContent=s.jaw_normal_forces_N[1].toFixed(2)+' N';$('#success').textContent=s.success?'LIFTED WITH BOTH JAWS':'Not yet';$('#clock').textContent=s.time_s.toFixed(2)+' s';}
async function stepUntil(command,total){show(await request('/api/lab05/command',command));const batch=Number($('#nsteps').value);if(!Number.isInteger(batch)||batch<1||batch>100)throw Error('Steps per click must be 1–100');for(let i=0;i<total;i+=batch){show(await request('/api/lab05/step',{steps:Math.min(batch,total-i)}));await new Promise(r=>setTimeout(r,10));}}
async function act(name,fn){if(busy)return;busy=true;$('#status').textContent=name+'…';try{await fn();$('#status').textContent=name+' finished. Check the measured object height and jaw contacts.';}catch(e){$('#status').textContent=e.message;}finally{busy=false;}}
$('#reset').onclick=()=>act('Reset',async()=>show(await request('/api/lab05/reset',{object_x:+$('#object-x').value})));
$('#close').onclick=()=>act('Close',async()=>stepUntil({lift_m:0,jaw_closure_m:.052},300));
$('#lift').onclick=()=>act('Lift',async()=>stepUntil({lift_m:.13,jaw_closure_m:.052},650));
$('#hold').onclick=()=>act('Hold',async()=>stepUntil({lift_m:.13,jaw_closure_m:.052},200));
$('#run').onclick=()=>act('Full protocol',async()=>{show(await request('/api/lab05/reset',{object_x:+$('#object-x').value}));await stepUntil({lift_m:0,jaw_closure_m:0},100);await stepUntil({lift_m:0,jaw_closure_m:.052},300);await stepUntil({lift_m:.13,jaw_closure_m:.052},650);await stepUntil({lift_m:.13,jaw_closure_m:.052},200);});
$('#miss').onclick=()=>act('Miss control',async()=>{show(await request('/api/lab05/reset',{object_x:.18}));await stepUntil({lift_m:0,jaw_closure_m:0},100);await stepUntil({lift_m:0,jaw_closure_m:.052},300);await stepUntil({lift_m:.13,jaw_closure_m:.052},650);await stepUntil({lift_m:.13,jaw_closure_m:.052},200);});
fetch('/api/lab05/state').then(r=>r.json()).then(show).catch(e=>$('#status').textContent=e.message);

$('#compare').onclick=async()=>{const button=$('#compare');button.disabled=true;$('#compare-results').replaceChildren();$('#compare-status').textContent='Running three independent simulations…';try{const trials=await request('/api/lab05/compare',{object_x:+$('#object-x').value,friction:+$('#friction').value,closure_m:+$('#closure').value});for(const [name,trial] of Object.entries(trials)){const m=trial.hold_metrics;const row=document.createElement('tr');for(const value of [name,(1000*m.minimum_elevation_m).toFixed(1),(100*m.bilateral_contact_fraction).toFixed(1),m.stable_success?'Yes':'No']){const cell=document.createElement('td');cell.textContent=value;row.append(cell);}$('#compare-results').append(row);}$('#compare-status').textContent='Comparison complete. Check whether the negative control fails.';}catch(e){$('#compare-status').textContent=e.message;}finally{button.disabled=false;}};
