/* Academy syllabus: 15 existing endpoints, honest model/sensor classifications.
   A checked item is manually reviewed, never an exam result. */
(() => {
"use strict";
const chapters=[
 {id:"foundation",no:"01",title:"Robot foundations",desc:"Three connected UR10e experiments"},
 {id:"learning",no:"02",title:"Learning by doing",desc:"Demonstrations, contacts, data and rewards"},
 {id:"intelligence",no:"03",title:"Policies & reasoning",desc:"Safe interfaces, models and checked plans"},
 {id:"human",no:"04",title:"Human–robot control",desc:"Teleoperation and spatial retargeting"}
];
const labs=[
 [1,"foundation","Control the robot","Control · UR10e","Make a six-joint UR10e follow a moving goal in MuJoCo. Change gain, measure TCP error, and repeat with zero feedback.","Live error, measured joint state, zero-gain control.","MuJoCo physics","jacobian ik inverse kinematics feedback"],
 [2,"foundation","See uncertain robot observations","Perception · MuJoCo","Capture real MuJoCo RGB images, segment the orange target and inspect camera calibration. Separately test noisy/missing Cartesian observations on the UR10e.","Measured observation RMSE, true TCP error and received/missed samples.","MuJoCo + synthetic sensing","perception noise occlusion vision world frame"],
 [3,"foundation","Plan around an obstacle","Planning · UR10e","Test bounded waypoints for a six-joint arm using MuJoCo obstacle contact checks.","Checked waypoints, TCP error and obstacle contacts.","MuJoCo planning","collision path waypoint"],
 [4,"learning","Learn from demonstrations","Imitation learning","Train a small behaviour-cloning student from a teacher in a separate two-link robot experiment.","Held-out action error against a do-nothing baseline.","Trained student","imitation demonstration bc"],
 [5,"learning","Understand physical grasping","Contact · manipulation","Use a simulated gripper to distinguish an actual object lift from a failed grasp.","Contact, friction and measured lift.","MuJoCo contact","grasp gripper"],
 [6,"learning","Build robot datasets","Data · replay","Record timestamped observations and actions, then replay a robotics trajectory.","Aligned samples and reproducible replay.","Recorded data","dataset timestamp lerobot"],
 [7,"learning","Learn by trial and error","Reinforcement learning","Train a tabular Q-learning policy on a MuJoCo rail and compare with a baseline.","Measured policy performance versus baseline.","Trained Q-policy","rl reward qlearning"],
 [8,"intelligence","Validate robot actions","Safety · contracts","Reject actions with incompatible frames, units, frequencies or robot limits.","Accepted and rejected action contracts.","Contract checks","safety units frames action"],
 [9,"intelligence","Serve a learned policy","Inference · API","Send a genuinely trained Q-policy through a checked local API; do not confuse it with a VLA.","Policy evaluation and bounded actions.","Learned policy","inference endpoint model"],
 [10,"intelligence","Connect robot embodiments","Interfaces · embodiment","Check robot observation and action compatibility before loading a checkpoint.","Action-space compatibility and preflight.","Adapter preflight","vla robot adapter"],
 [11,"intelligence","Learn a world model","Dynamics · prediction","Fit a transition model and compare model-predictive control with a reference.","Prediction and control error.","Fitted dynamics","world model mpc"],
 [12,"intelligence","Reason about robot tasks","Task planning · verification","Run inspect-before-sort steps and check whether their outcomes actually succeed.","Ordered plan with verified outcomes.","Task reasoning","agent planning reasoning"],
 [13,"intelligence","Coordinate robotic agents","Multi-agent · safety","Compare planner, critic and safety gate; default fixtures are not pretrained VLMs.","Recorded safety decisions and fixture limits.","Agent fixtures","multi agent critic vlm"],
 [14,"human","Teleoperate a robot","Operator · remote control","Apply simulated Cartesian input with clutch and deadman safeguards.","Bounded commands and intervention outcomes.","Simulated operator","teleoperation haptic human"],
 [15,"human","Retarget tracked 6D poses","XR / VR · retargeting","Map recorded or synthetic 6D tracked poses into bounded robot commands.","Frame transforms and validated commands.","Synthetic / recorded","vr xr pose tracking"]
];
const $=id=>document.getElementById(id);
const key="physical-ai-academy-reviewed-v1";
let current="all",search="",reviewed=new Set();
try {const saved=JSON.parse(localStorage.getItem(key)||"[]");if(Array.isArray(saved))reviewed=new Set(saved.filter(n=>Number.isInteger(n)&&n>=1&&n<=15));}
catch(_){}
function save(){try{localStorage.setItem(key,JSON.stringify([...reviewed].sort((a,b)=>a-b)));}catch(_){}}
function el(tag,cls,txt){const e=document.createElement(tag);if(cls)e.className=cls;if(txt!==undefined)e.textContent=txt;return e;}
function n2(n){return String(n).padStart(2,"0");}
function progress(){
 $("review-count").textContent=reviewed.size+" / 15";
 $("review-fill").style.width=(reviewed.size/15*100)+"%";
 $("review-progress").setAttribute("aria-valuenow",String(reviewed.size));
}
function makeCard(l){
 const [n,phase,title,topic,description,evidence,kind]=l;
 const card=el("article","lab-card"),top=el("div","lab-topline");
 top.append(el("span","lab-num",n2(n)),el("span","lab-chip",kind));
 card.append(top,el("h4","",title),el("p","lab-desc",description));
 const proof=el("div","lab-proof");
 proof.append(el("span","proof-symbol","↳"),el("span","",evidence));card.append(proof);
 const bottom=el("div","lab-card-actions");
 const link=el("a","lab-open","Open lab "+n2(n)+" ↗");
 link.href=n===1?"/":"/lab"+n2(n);
 link.setAttribute("aria-label","Open Lab "+n2(n)+": "+title);
 const button=el("button","lab-check",reviewed.has(n)?"✓ Reviewed":"Mark reviewed");
 button.type="button";button.setAttribute("aria-pressed",String(reviewed.has(n)));
 button.setAttribute("aria-label","Mark Lab "+n2(n)+" manually reviewed");
 button.addEventListener("click",()=>{
  if(reviewed.has(n))reviewed.delete(n);else reviewed.add(n);
  button.textContent=reviewed.has(n)?"✓ Reviewed":"Mark reviewed";
  button.setAttribute("aria-pressed",String(reviewed.has(n)));
  save();progress();
 });
 bottom.append(link,button);card.append(bottom);return card;
}
function render(){
 const target=$("phase-sections");target.replaceChildren();
 const words=search.toLowerCase().trim().split(/\s+/).filter(Boolean);
 let total=0;
 chapters.filter(ch=>current==="all"||current===ch.id).forEach(ch=>{
  const items=labs.filter(l=>l[1]===ch.id&&words.every(w=>l.join(" ").toLowerCase().includes(w)));
  if(!items.length)return;
  total+=items.length;
  const section=el("section","phase-section");section.id="chapter-"+ch.id;
  const heading=el("div","phase-heading");
  heading.append(el("span","chapter-number","CH "+ch.no),el("h3","",ch.title),el("p","",ch.desc));section.append(heading);
  const grid=el("div","lab-grid");items.forEach(l=>grid.append(makeCard(l)));section.append(grid);target.append(section);
 });
 $("result-count").textContent="Showing "+total+" of 15 labs";$("no-matches").hidden=total>0;
}
function choose(id){
 if(id!=="all"&&!chapters.some(ch=>ch.id===id))return;
 current=id;document.querySelectorAll("[data-phase]").forEach(b=>{
  const active=b.dataset.phase===id;b.classList.toggle("selected",active);b.setAttribute("aria-pressed",String(active));
 });render();
}
document.querySelectorAll("[data-phase]").forEach(b=>b.addEventListener("click",()=>{
 choose(b.dataset.phase);$("pathway").scrollIntoView({behavior:"smooth",block:"start"});
}));
$("lab-search").addEventListener("input",e=>{search=e.target.value;render();});
$("clear-filters").addEventListener("click",()=>{$("lab-search").value="";search="";choose("all");});
$("reset-review").addEventListener("click",()=>{
 if(reviewed.size&&window.confirm("Clear your manual review checklist for all 15 labs?")){
  reviewed.clear();save();progress();render();
 }
});
progress();render();
})();
