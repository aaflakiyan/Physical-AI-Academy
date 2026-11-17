// Lab 02: the camera image and pose estimate come from the same MuJoCo-backed server.
const $ = (id) => document.getElementById(id);
const controls = ['x','y','occlusion','jitter','bias','gain','vision'];
let running = false, stepping = false, connected = false;
const mapX = x => 330 + x * 355, mapY = y => 250 - y * 355;
const loc = p => `${mapX(p[0])},${mapY(p[1])}`;
async function api(path, body) {
  const opt = body === undefined ? {} : {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)};
  const response = await fetch(path, opt);
  const result = await response.json();
  if (!response.ok) throw new Error(typeof result.detail === 'string' ? result.detail : 'Request failed');
  return result;
}
function message(s) { $('message').textContent = s || ''; }
function updateLabels() {
  for (const id of ['x','y']) $(`${id}-val`).textContent = `${(+$(`${id}`).value).toFixed(2)} m`;
  $('occlusion-val').textContent = `${Math.round(+$('occlusion').value*100)}%`;
  $('jitter-val').textContent = `${$('jitter').value} px`;
  $('bias-val').textContent = `${$('bias').value} px`;
  $('gain-val').textContent = (+$('gain').value).toFixed(1);
}
function draw(s) {
  $('arm1').setAttribute('d',`M${loc([0,0])}L${loc(s.elbow_xy_m)}`);
  $('arm2').setAttribute('d',`M${loc(s.elbow_xy_m)}L${loc(s.tip_xy_m)}`);
  for (const [id,p] of [['elbow',s.elbow_xy_m],['tip',s.tip_xy_m],['target',s.target_xy_m]]) {
    $(id).setAttribute('cx',mapX(p[0]));$(id).setAttribute('cy',mapY(p[1]));
  }
  const v = s.vision, estimate = v.estimate_xy_m;
  $('estimate').style.display = estimate ? '' : 'none';
  if (estimate) { $('estimate').setAttribute('cx',mapX(estimate[0]));$('estimate').setAttribute('cy',mapY(estimate[1])); }
  $('error').textContent = `${(s.error_m*100).toFixed(1)} cm`;
  $('loc-error').textContent = v.localisation_error_m === null ? 'No target' : `${(v.localisation_error_m*100).toFixed(1)} cm`;
  $('detection-rate').textContent = `${(v.detection_rate*100).toFixed(0)}%`;
  $('result').textContent = s.success ? 'Reached' : v.enabled && !v.detected ? 'Target lost' : 'Tracking';
  $('camera-img').src = `/api/lab02/frame?t=${Date.now()}`;
  const dot = $('pixel-dot');dot.hidden = !v.detected;
  if (v.detected) {dot.style.left = `${v.centroid_uv_px[0]/v.camera.width_px*100}%`;dot.style.top=`${v.centroid_uv_px[1]/v.camera.width_px*100}%`;}
}
async function configure() {
  updateLabels();
  try {
    const s = await api('/api/lab02/config', {x:+$('x').value,y:+$('y').value,gain:+$('gain').value,
      occlusion:+$('occlusion').value,jitter_px:+$('jitter').value,
      calibration_bias_px:+$('bias').value,vision_enabled:$('vision').checked});
    draw(s);message('');
  } catch(e) {message(e.message);}
}
async function reset() {
  running=false;$('play').textContent='▶ Run physics';
  try {draw(await api('/api/lab02/reset',{}));message('');}catch(e){message(e.message);}
}
async function stepOnce() {
  if(stepping)return;
  stepping=true;
  try {draw(await api('/api/lab02/step',{steps:10}));message('');}
  catch(e){running=false;$('play').textContent='▶ Run physics';message(e.message);}
  finally{stepping=false;}
}
function animate(){if(!running)return;stepOnce().finally(()=>{if(running)setTimeout(animate,65);});}
$('play').addEventListener('click',()=>{if(!connected)return;running=!running;$('play').textContent=running?'Ⅱ Pause':'▶ Run physics';if(running)animate();});
$('step').addEventListener('click',stepOnce);$('reset').addEventListener('click',reset);
for (const id of controls) $(id).addEventListener(id==='vision'?'change':'input', configure);
const root = 'https://github.com/aaflakiyan/Physical-AI-Academy/blob/main/physical_ai_lab/';
const stages = {
  project: {title:'Project the target into an RGB frame', file:'vision.py',
    description:'The virtual camera uses known intrinsics, depth and a top-down frame to draw an orange marker. The pixel image is synthetic.',
    code:`uv = camera.project(target_xy_m)\n# u = cx + fx*x/depth\n# v = cy - fy*y/depth\nframe = synthetic_rgb(camera, target_xy_m)`},
  detect: {title:'Extract a position from RGB pixels',file:'vision.py',
    description:'Threshold the orange pixels and average their locations. Occlusion removes pixels; no detection means no target position.',
    code:`mask = (r > 180) & (r > g * 1.45) & (r > b * 1.6) & (g < 145)\nyy, xx = np.nonzero(mask)\nif xx.size < 3: return None\nreturn np.array([float(xx.mean()), float(yy.mean())])`},
  transform: {title:'Convert camera pixels to world metres',file:'vision.py',
    description:'Back-project the measured centroid to a known target-height plane. A wrong principal point creates a systematic world-position error.',
    code:`cx = self.centre_px + calibration_bias_px\ncy = self.centre_px + calibration_bias_px\nreturn np.array([(u-cx)*self.depth_m/self.fx_px,\n                 -(v-cy)*self.depth_m/self.fy_px])`},
  act: {title:'Use estimated target coordinates for control',file:'vision_engine.py',
    description:'Lab 02 replaces the normal target-observation hook. If detection fails, the controller keeps its last command rather than reading ground truth.',
    code:`def _target_observation(self, q):\n    if not self.vision_enabled:\n        return super()._target_observation(q)\n    return self._sense_target()`}
};
function showStage(name){
  const stage=stages[name];$('code-title').textContent=stage.title;$('code-desc').textContent=stage.description;
  $('source-code').textContent=stage.code;$('source-link').href=root+stage.file;
  document.querySelectorAll('[data-stage]').forEach(b=>b.classList.toggle('active',b.dataset.stage===name));
}
document.querySelectorAll('[data-stage]').forEach(b=>b.addEventListener('click',()=>showStage(b.dataset.stage)));
showStage('project');updateLabels();
api('/api/lab02/state').then(s=>{connected=true;$('engine-status').textContent='MuJoCo ready';draw(s);}).catch(e=>{
  $('engine-status').textContent='Engine unavailable';message(`Install the Python package and start the server. ${e.message}`);
});
