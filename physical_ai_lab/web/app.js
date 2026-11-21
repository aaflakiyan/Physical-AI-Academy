// Lab 01: browser 3-D teaching view of measured, server-side MuJoCo positions.
// Every robot pose comes from /api/state or /api/step; never animate a fake robot.
'use strict';
const $ = (id) => document.getElementById(id);
const canvas = $('scene');
const ctx = canvas.getContext('2d');
const sliders = ['x', 'y', 'z', 'gain', 'noise'];
let state = null;
let running = false;
let stepping = false;
let connected = false;
let configTimer = null;
let nativeMode = false;
let nativeBlobUrl = null;
let nativeBusy = false;
let azimuth = -0.76, elevation = 0.48, zoom = 1.55;
let pointer = null;

async function api(route, body) {
  const init = body === undefined ? {} : {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)};
  const response = await fetch(route, init);
  const payload = await response.json();
  if (!response.ok) throw new Error(typeof payload.detail === 'string' ? payload.detail : `HTTP ${response.status}`);
  return payload;
}
function message(text) {$('message').textContent = text || '';}
function signed(v) {return `${v >= 0 ? '+' : '−'}${Math.abs(v).toFixed(2)} m`;}
function updateLabels(){
  for (const axis of ['x','y','z']) $(axis+'-val').value = signed(Number($(axis).value));
  $('gain-val').value = Number($('gain').value).toFixed(1);
  $('noise-val').value = `${(Number($('noise').value)*1000).toFixed(0)} mm`;
}
function stop(){running=false;$('play').textContent='▶ Start simulation';$('play').setAttribute('aria-pressed','false');}
function onState(s){
  state=s;
  $('error').textContent=`${(100*s.error_m).toFixed(1)} cm`;
  $('time').textContent=`${s.time_s.toFixed(2)} s`;
  $('outcome').textContent=s.success ? '✓ Reached' : 'Approaching';
  $('outcome').style.color=s.success ? '#11856d' : '#204557';
  $('status-detail').textContent=s.success ? 'Within 3.0 cm' : 'Distance to orange marker';
  updateChart(s.history||[]);
  drawScene();
  if (nativeMode) refreshNative();
}
function updateChart(history){
  const svg=$('history'), trace=$('trace');
  if(!history.length){trace.setAttribute('d','');return;}
  const maxErr=Math.max(0.08,...history.map(p=>p.error))*1.12;
  const y=(err)=>181-161*err/maxErr;
  const points=history.map((p,i)=>`${45+501*i/Math.max(1,history.length-1)} ${y(p.error).toFixed(2)}`);
  trace.setAttribute('d',points.map((p,i)=>`${i===0?'M':'L'}${p}`).join(' '));
  const cutoff=svg.querySelector('line');
  if(cutoff){cutoff.setAttribute('y1',y(0.03));cutoff.setAttribute('y2',y(0.03));}
  const cutoffLabel=svg.querySelector('text');
  if(cutoffLabel) cutoffLabel.setAttribute('y',y(0.03)+4);
}

// Lightweight orbitable 3-D projection: no GPU, CDN or external JavaScript library.
// The real simulator supplies the 3-D link and target positions; geometry is schematic.
function viewSize(){
  const pixelRatio=Math.min(window.devicePixelRatio||1,2);
  const w=canvas.clientWidth||940, h=canvas.clientHeight||490;
  if(canvas.width!==Math.round(w*pixelRatio)||canvas.height!==Math.round(h*pixelRatio)){
    canvas.width=Math.round(w*pixelRatio);canvas.height=Math.round(h*pixelRatio);
  }
  ctx.setTransform(pixelRatio,0,0,pixelRatio,0,0);
  return {w,h};
}
function view(p,w,h){
  const tcp=state?.tcp_xyz_m || [0,0,0.7];
  const focus=[tcp[0]*.46,tcp[1]*.46,Math.max(.2,tcp[2]*.55)];
  const v=p.map((x,i)=>x-focus[i]);
  const ca=Math.cos(azimuth),sa=Math.sin(azimuth),ce=Math.cos(elevation),se=Math.sin(elevation);
  const horizontal=-sa*v[0]+ca*v[1];
  const vertical=-se*ca*v[0]-se*sa*v[1]+ce*v[2];
  const depth=ce*ca*v[0]+ce*sa*v[1]+se*v[2];
  const px=Math.max(135,Math.min(w,h)*0.45*zoom)*2.3/(2.3-depth*0.42);
  return {x:w*.51+horizontal*px,y:h*.57-vertical*px,k:px,d:depth};
}
function segment(a,b,w,h,color,width,dashed=false){
  const p=view(a,w,h),q=view(b,w,h);
  ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.lineTo(q.x,q.y);ctx.lineWidth=width;
  ctx.strokeStyle=color;ctx.lineCap='round';ctx.setLineDash(dashed?[6,7]:[]);ctx.stroke();ctx.setLineDash([]);
}
function disc(p,r,w,h,fill,stroke=null){
  const v=view(p,w,h);ctx.beginPath();ctx.arc(v.x,v.y,Math.max(2,r*v.k),0,Math.PI*2);
  ctx.fillStyle=fill;ctx.fill();if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=2;ctx.stroke();}
}
function label(str,p,w,h,color,dx=0,dy=0){
  const v=view(p,w,h);ctx.font='700 12px Inter, system-ui, sans-serif';ctx.fillStyle=color;
  ctx.fillText(str,Math.min(w-110,Math.max(15,v.x+dx)),Math.min(h-27,Math.max(60,v.y+dy)));
}
function drawScene(){
  if(!ctx)return;
  const {w,h}=viewSize();ctx.clearRect(0,0,w,h);
  // World XY ground grid with 25 cm spacing.
  const gridColor='#224452';
  for(let i=-5;i<=5;i++){
    segment([i*.25,-1.25,0],[i*.25,1.25,0],w,h,gridColor,.75);
    segment([-1.25,i*.25,0],[1.25,i*.25,0],w,h,gridColor,.75);
  }
  segment([0,0,0],[.30,0,0],w,h,'#c87068',2.3);
  segment([0,0,0],[0,.30,0],w,h,'#6ca6a0',2.3);
  segment([0,0,0],[0,0,.30],w,h,'#82acd6',2.3);
  label('X',[.35,0,0],w,h,'#e9a49a');label('Y',[0,.35,0],w,h,'#a6dbd0');label('Z',[0,0,.35],w,h,'#bed0ed');
  if(!state){ctx.fillStyle='#b6d1d9';ctx.font='14px system-ui';ctx.fillText('Connecting to MuJoCo…',w*.40,h*.5);return;}
  const pts=state.links_xyz_m;
  // Soft projected shadow, fixed to world floor.
  for(let i=1;i<pts.length;i++)segment([pts[i-1][0],pts[i-1][1],0],[pts[i][0],pts[i][1],0],w,h,'#0c18227a',10);
  disc([0,0,.015],.13,w,h,'#233f4a','#3f6b78');
  // Links use their actual MuJoCo body-frame origins; their outline is approximate.
  const widths=[.09,.095,.074,.065,.055,.05,.046];
  const colors=['#316a7d','#8ab0bb','#89aeba','#7f9fae','#4192a4','#7b9eaa','#4f899b'];
  const order=pts.slice(1).map((p,i)=>({i,d:view(p,w,h).d})).sort((a,b)=>a.d-b.d);
  // Back-to-front segments with a light bevel; goal marker deliberately drawn after the arm.
  for(const {i} of order){
    const a=pts[i],b=pts[i+1];const r=widths[i]||.05;
    const wa=Math.max(6,view(a,w,h).k*r*1.65),wb=Math.max(6,view(b,w,h).k*r*1.65);
    segment(a,b,w,h,'#122932',Math.max(wa,wb)+5);
    segment(a,b,w,h,colors[i],Math.max(wa,wb));
    segment(a,b,w,h,'#c8e4e9aa',Math.max(1,Math.max(wa,wb)*.17));
  }
  pts.slice(1,-1).forEach((p,i)=>disc(p,i<3?.065:.046,w,h,'#2b5b6d','#9cc4cb'));
  const tcp=state.tcp_xyz_m, target=state.target_xyz_m;
  // Vertical guide and error vector distinguish XYZ position from planar motion.
  segment([target[0],target[1],0],target,w,h,'#e8a86e88',1.5,true);
  disc([target[0],target[1],.01],.072,w,h,'#f4a96524','#d9966566');
  segment(tcp,target,w,h,'#edc084',2.3,true);
  disc(target,.036,w,h,'#fea66e','#fff1dc');
  disc(tcp,.027,w,h,'#51e4bc','#d8fff0');
  label('TARGET',target,w,h,'#ffcba5',14,-12);
  label('TCP',tcp,w,h,'#a3f6df',15,20);
  ctx.fillStyle='#aac8d3';ctx.font='12px system-ui';ctx.fillText('WORLD FRAME · METRES',21,h-49);
  ctx.fillStyle='#81a6b5';ctx.font='11px system-ui';ctx.fillText('UR10e / 6 JOINTS',w-132,h-49);
}
function resetCamera(which){
  nativeMode=false;$('rendered-frame').hidden=true;canvas.hidden=false;
  azimuth=which==='top'?-Math.PI/2:which==='front'?-Math.PI/2:-.76;
  elevation=which==='top'?1.53:which==='front'?.05:.48;
  document.querySelectorAll('.camera-choice').forEach(btn=>{
    const yes=btn.dataset.camera===which;btn.classList.toggle('active',yes);btn.setAttribute('aria-pressed',String(yes));
  });
  $('native-camera').classList.remove('active');drawScene();
}
canvas.addEventListener('pointerdown',e=>{pointer={x:e.clientX,y:e.clientY};canvas.setPointerCapture(e.pointerId);canvas.classList.add('dragging');});
canvas.addEventListener('pointermove',e=>{
  if(!pointer)return;const dx=e.clientX-pointer.x,dy=e.clientY-pointer.y;
  azimuth+=dx*.008;elevation=Math.max(-.08,Math.min(1.54,elevation+dy*.007));
  pointer={x:e.clientX,y:e.clientY};drawScene();
});
canvas.addEventListener('pointerup',()=>{pointer=null;canvas.classList.remove('dragging');});
canvas.addEventListener('pointercancel',()=>{pointer=null;canvas.classList.remove('dragging');});
canvas.addEventListener('wheel',e=>{e.preventDefault();zoom=Math.max(.55,Math.min(2.1,zoom*Math.exp(-e.deltaY*.001)));drawScene();},{passive:false});
window.addEventListener('resize',drawScene);
document.querySelectorAll('.camera-choice').forEach(btn=>btn.addEventListener('click',()=>resetCamera(btn.dataset.camera)));
async function refreshNative(){
  if(!nativeMode||nativeBusy)return;
  nativeBusy=true;
  try{
    const response=await fetch('/api/lab01/frame',{cache:'no-store'});
    if(!response.ok){let detail='The OpenGL renderer is not available on this machine.';try{detail=(await response.json()).detail||detail;}catch{}throw new Error(detail);}
    const url=URL.createObjectURL(await response.blob());
    const img=$('rendered-frame'), previous=nativeBlobUrl;
    img.src=url;img.hidden=false;canvas.hidden=true;nativeBlobUrl=url;
    if(previous)URL.revokeObjectURL(previous);
  }catch(e){resetCamera('iso');message(`Optional MuJoCo camera unavailable. Using the 3D state viewer. ${e.message}`);}
  finally{nativeBusy=false;}
}
$('native-camera').addEventListener('click',()=>{
  nativeMode=true;document.querySelectorAll('.camera-choice').forEach(btn=>btn.classList.remove('active'));
  $('native-camera').classList.add('active');refreshNative();
});

// Four concepts and the *real* code fragments, from ur10e_lab.py.
const lessons=[
  {title:'Give the robot a 3D goal',body:'The green tool centre point (TCP) must reach the orange marker. Both coordinates come from the same MuJoCo world frame and are measured in metres.',task:'Press “Start simulation” and watch the position error fall. Drag the 3D view to look around the arm.',code:'tcp = self.data.site("tcp").xpos.copy()\nerror = np.linalg.norm(self.target - tcp)',caption:'State is read directly from MuJoCo; the target is known, not detected by a camera.'},
  {title:'Turn error into joint motion',body:'There are six joints, but only three target coordinates (X, Y, Z). A 3×6 Jacobian describes how small joint movements change the tool position. Damped least squares chooses a bounded joint velocity.',formula:'q̇ = Jᵀ(JJᵀ + λ²I)⁻¹ · gain · (target − observed)',task:'Raise the gain slightly. Does the robot reach the target faster? A higher gain is not always better.',code:'J = jac_pos[:, self.dof_ids]  # 3 × 6\ndq = J.T @ np.linalg.solve(\n    J @ J.T + DAMPING**2 * np.eye(3),\n    self.gain * error\n)',caption:'The damping term reduces extreme velocities near singular configurations.'},
  {title:'Make one change and compare',body:'MuJoCo advances the joint dynamics. A position servo tracks each small joint update. The controller runs every five simulation steps; position noise imitates imperfect sensing.',task:'Try gain 1.8 then gain 0, resetting between runs. Next, add 10 mm noise. Observe both behaviour and measured error.',code:'dq = np.clip(dq, -0.70, 0.70)\nproposed = q + 0.020 * dq\nself.data.ctrl[self.ctrl_ids] = np.clip(\n    proposed, lower, upper\n)\nself.mujoco.mj_step(self.model, self.data)',caption:'Velocity bounds and joint limits apply before advancing the actual physics.'},
  {title:'Check the evidence',body:'Success means the measured 3D TCP error is less than 0.03 m. The live plot records the error after each step batch. The no-feedback experiment is a negative control.',task:'Can you explain why the no-feedback robot does not reach the target, even though MuJoCo keeps stepping?',code:'tcp = self.data.site("tcp").xpos.copy()\nerror = float(np.linalg.norm(\n    self.target - tcp\n))\nsuccess = error < 0.03',caption:'A classical controller is not a trained AI policy or a real-robot result.'}
];
let lessonIndex=0;
function lessonView(){
  const L=lessons[lessonIndex];
  $('lesson-content').innerHTML=`<h3>${L.title}</h3><p>${L.body}</p>${L.formula?`<div class="formula">${L.formula}</div>`:''}<div class="step-task"><strong>YOUR TURN</strong><p>${L.task}</p></div>`;
  $('lesson-code').textContent=L.code;$('code-caption').textContent=L.caption;
  $('lesson-progress').textContent=`STEP ${lessonIndex+1} OF 4`;
  $('lesson-prev').disabled=lessonIndex===0;$('lesson-next').textContent=lessonIndex===3?'Open full lesson ↗':'Next concept →';
  document.querySelectorAll('[data-lesson]').forEach(btn=>{const yes=Number(btn.dataset.lesson)===lessonIndex;btn.classList.toggle('active',yes);btn.setAttribute('aria-selected',String(yes));});
}
$('lesson-prev').addEventListener('click',()=>{lessonIndex=Math.max(0,lessonIndex-1);lessonView();});
$('lesson-next').addEventListener('click',()=>{
  if(lessonIndex===3)window.open('https://github.com/aaflakiyan/Physical-AI-Academy/blob/main/docs/LESSON_01.md','_blank','noopener');
  else{lessonIndex++;lessonView();}
});
document.querySelectorAll('[data-lesson]').forEach(btn=>btn.addEventListener('click',()=>{lessonIndex=Number(btn.dataset.lesson);lessonView();}));
lessonView();

async function configure(){
  if(!connected)return;
  try{
    const s=await api('/api/config',{x:+$('x').value,y:+$('y').value,z:+$('z').value,gain:+$('gain').value,noise:+$('noise').value});
    onState(s);message('');
  }catch(e){message(e.message);}
}
sliders.forEach(id=>$(id).addEventListener('input',()=>{
  updateLabels();clearTimeout(configTimer);configTimer=setTimeout(configure,130);
}));
$('zero-gain').addEventListener('click',()=>{$('gain').value='0';updateLabels();configure();});
async function reset(){stop();try{onState(await api('/api/reset',{}));message('');}catch(e){message(e.message);}}
async function stepOnce(){
  if(stepping||!connected)return;
  stepping=true;
  try{onState(await api('/api/step',{steps:25}));message('');}
  catch(e){stop();message(e.message);}
  finally{stepping=false;}
}
async function tick(){if(!running)return;await stepOnce();if(running)setTimeout(tick,45);}
$('play').addEventListener('click',()=>{if(!connected)return;if(running)stop();else{running=true;$('play').textContent='Ⅱ Pause';$('play').setAttribute('aria-pressed','true');tick();}});
$('step').addEventListener('click',stepOnce);
$('reset').addEventListener('click',reset);
updateLabels();drawScene();
api('/api/state').then(s=>{
  connected=true;$('engine-status').textContent='● MuJoCo connected';
  ['play','step','reset'].forEach(id=>$(id).disabled=false);onState(s);
}).catch(e=>{
  $('engine-status').textContent='● Engine unavailable';$('engine-status').classList.add('offline');
  message(`Could not load the UR10e. Install the project dependencies and run the Python server. ${e.message}`);
});
