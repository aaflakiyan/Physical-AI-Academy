'use strict';
const canvas=document.querySelector('#scene'),c=canvas.getContext('2d');
const $=s=>document.querySelector(s);
let state=null,playing=false,running=false;
async function api(path,data){
 const opts=data===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)};
 const r=await fetch(path,opts),val=await r.json();
 if(!r.ok)throw Error(val.detail||`HTTP ${r.status}`); return val;
}
function xy(x,y){return [350+340*x,350-340*y];}
function line(a,b,color,width=4,alpha=1){c.save();c.globalAlpha=alpha;c.strokeStyle=color;c.lineWidth=width;c.lineCap='round';c.beginPath();c.moveTo(...a);c.lineTo(...b);c.stroke();c.restore();}
function dot(p,r,col){c.beginPath();c.fillStyle=col;c.arc(...p,r,0,Math.PI*2);c.fill();}
function draw(){
 c.clearRect(0,0,700,620);c.fillStyle='#f7fbfd';c.fillRect(0,0,700,620);
 for(let i=-.9;i<1;i+=.1){let x=xy(i,0)[0],y=xy(0,i)[1];line([x,12],[x,608],'#e5edf4',1);line([12,y],[688,y],'#e5edf4',1)}
 line(xy(-.85,0),xy(.85,0),'#a2b8c8',1);line(xy(0,-.72),xy(0,.98),'#a2b8c8',1);
 if(!state)return;
 const ob=state.obstacle,p=xy(ob.x,ob.y);dot(p,ob.radius*340,'#f9d9cf');
 c.beginPath();c.arc(...p,(ob.radius+.04)*340,0,2*Math.PI);c.strokeStyle='#e98a74';c.setLineDash([6,6]);c.lineWidth=2;c.stroke();c.setLineDash([]);dot(p,8,'#e47755');
 const path=state.path_tip_xy_m||[];
 for(let i=1;i<path.length;i++)line(xy(...path[i-1]),xy(...path[i]),'#48a69a',3,.9);
 const q=state.q_rad,e=[.4*Math.cos(q[0]),.4*Math.sin(q[0])],tip=state.tip_xy_m;
 line(xy(0,0),xy(...e),'#2c588e',18);line(xy(...e),xy(...tip),'#4a93ae',14);
 dot(xy(0,0),11,'#174469');dot(xy(...e),10,'#174469');dot(xy(...tip),11,'#278a69');
 dot(xy(...state.target_xy_m),11,'#f2b359');
 c.fillStyle='#567187';c.font='14px system-ui';c.fillText('Goal',...xy(state.target_xy_m[0]+.045,state.target_xy_m[1]+.03));
}
function present(next){
 state=next;draw();
 $('#error').textContent=`${(next.error_m*100).toFixed(2)} cm`;
 $('#clearance').textContent=`${(next.clearance_m*100).toFixed(2)} cm`;
 $('#collisions').textContent=next.collision_steps;
 $('#contacts').textContent=next.mujoco_contacts;
 $('#nodes').textContent=next.planning?.explored_nodes??'—';
 $('#length').textContent=next.planning?.joint_path_length_rad===undefined?'—':`${Number(next.planning.joint_path_length_rad).toFixed(2)} rad`;
 $('#time').textContent=`${next.time_s.toFixed(2)} s`;
 const status=next.planning?.reason||'Select a plan or baseline.';
 $('#status').textContent=`${status}${next.completed?' · path complete':''}${next.success?' · target reached':''}`;
}
async function execute(task){try{present(await task())}catch(e){$('#status').textContent=e.message}}
$('#plan').onclick=()=>execute(async()=>{await api('/api/lab03/config',{x:+$('#x').value,y:+$('#y').value});return api('/api/lab03/plan',{mode:'astar'})});
$('#direct').onclick=()=>execute(async()=>{await api('/api/lab03/config',{x:+$('#x').value,y:+$('#y').value});return api('/api/lab03/plan',{mode:'direct'})});
$('#run').onclick=()=>execute(()=>api('/api/lab03/step',{steps:100}));
$('#reset').onclick=()=>{playing=false;execute(()=>api('/api/lab03/reset',{}))};
$('#play').onclick=()=>{playing=!playing;if(playing&&!running)loop()};
async function loop(){running=true;while(playing){try{present(await api('/api/lab03/step',{steps:50}));if(state.completed){playing=false;break}}catch(e){$('#status').textContent=e.message;playing=false;break}await new Promise(done=>setTimeout(done,40))}running=false}
execute(()=>api('/api/lab03/state'));
