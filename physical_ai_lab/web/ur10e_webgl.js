/* Local, dependency-free WebGL2 viewer of measured MuJoCo state.
 * The physics and joint transforms are always supplied by Python/MuJoCo.
 * Geometry is a clean teaching schematic, NOT the official UR10e CAD mesh.
 * Browser WebGL2 (including integrated graphics) is optional: Canvas2D remains.
 */
(() => {
  "use strict";
  const plus = (a,b) => a.map((x,i)=>x+b[i]);
  const minus = (a,b) => a.map((x,i)=>x-b[i]);
  const times = (a,k) => a.map(x=>x*k);
  const dot = (a,b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  const cross = (a,b) => [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
  const unit = a => { const n=Math.hypot(...a); return n>1e-9?times(a,1/n):[0,0,1]; };
  function perspective(fov,aspect,near,far) {
    const f=1/Math.tan(fov/2), r=1/(near-far);
    return new Float32Array([f/aspect,0,0,0, 0,f,0,0, 0,0,(far+near)*r,-1, 0,0,2*far*near*r,0]);
  }
  function lookAt(eye,centre) {
    const forward=unit(minus(centre,eye)), right=unit(cross(forward,[0,0,1]));
    const up=cross(right,forward);
    return new Float32Array([
      right[0],up[0],-forward[0],0,
      right[1],up[1],-forward[1],0,
      right[2],up[2],-forward[2],0,
      -dot(right,eye),-dot(up,eye),dot(forward,eye),1
    ]);
  }
  function multiply(a,b) {
    const result=new Float32Array(16);
    for(let col=0;col<4;col++) for(let row=0;row<4;row++) {
      let sum=0;for(let k=0;k<4;k++) sum+=a[k*4+row]*b[col*4+k];
      result[col*4+row]=sum;
    }
    return result;
  }
  function shader(gl,type,source) {
    const s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);
    if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s));
    return s;
  }
  function create(canvas) {
    if(!canvas) return null;
    const gl=canvas.getContext("webgl2",{antialias:true,depth:true,alpha:false});
    if(!gl) return null;
    let program;
    try {
      program=gl.createProgram();
      gl.attachShader(program,shader(gl,gl.VERTEX_SHADER,`#version 300 es
        layout(location=0) in vec3 p; layout(location=1) in vec3 n;
        layout(location=2) in vec3 c; uniform mat4 mvp;
        out vec3 vColor;
        void main(){
          float ambient=0.56;
          float diffuse=max(0.0,dot(normalize(n),normalize(vec3(-0.35,-0.55,0.78))));
          vColor=c*(ambient+0.44*diffuse);
          gl_Position=mvp*vec4(p,1.0);
        }`));
      gl.attachShader(program,shader(gl,gl.FRAGMENT_SHADER,`#version 300 es
        precision mediump float; in vec3 vColor; out vec4 outColor;
        void main(){outColor=vec4(vColor,1.0);}`));
      gl.linkProgram(program);
      if(!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
    } catch(error){console.warn("WebGL2 scene unavailable:",error);return null;}
    const buffer=gl.createBuffer(),matrix=gl.getUniformLocation(program,"mvp");
    gl.useProgram(program);
    gl.enable(gl.DEPTH_TEST);
    gl.disable(gl.CULL_FACE);
    const vertices=[];
    const vert=(p,n,c)=>vertices.push(...p,...n,...c);
    function tri(a,b,c,colour) {
      const normal=unit(cross(minus(b,a),minus(c,a)));
      vert(a,normal,colour);vert(b,normal,colour);vert(c,normal,colour);
    }
    function quad(a,b,c,d,colour) {tri(a,b,c,colour);tri(a,c,d,colour);}
    function cylinder(a,b,r,colour,segments=12) {
      const axis=minus(b,a),distance=Math.hypot(...axis);
      if(distance<0.0001) return;
      const direction=times(axis,1/distance);
      const reference=Math.abs(direction[2])<0.9?[0,0,1]:[0,1,0];
      const u=unit(cross(direction,reference)),v=cross(direction,u);
      for(let k=0;k<segments;k++){
        const t=k*2*Math.PI/segments, t2=(k+1)*2*Math.PI/segments;
        const side1=plus(times(u,r*Math.cos(t)),times(v,r*Math.sin(t)));
        const side2=plus(times(u,r*Math.cos(t2)),times(v,r*Math.sin(t2)));
        const a1=plus(a,side1),a2=plus(a,side2),b1=plus(b,side1),b2=plus(b,side2);
        quad(a1,a2,b2,b1,colour);
        tri(a,a2,a1,colour);tri(b,b1,b2,colour);
      }
    }
    function sphere(c,r,colour,slices=12,stacks=8) {
      const at=(lat,lon)=>[
        c[0]+r*Math.cos(lat)*Math.cos(lon),
        c[1]+r*Math.cos(lat)*Math.sin(lon),
        c[2]+r*Math.sin(lat)
      ];
      for(let row=0;row<stacks;row++){
        const lat=-Math.PI/2+row*Math.PI/stacks,lat2=lat+Math.PI/stacks;
        for(let col=0;col<slices;col++){
          const lon=col*2*Math.PI/slices,lon2=(col+1)*2*Math.PI/slices;
          quad(at(lat,lon),at(lat,lon2),at(lat2,lon2),at(lat2,lon),colour);
        }
      }
    }
    function floor() {
      const tile=0.20,span=6;
      for(let x=-span;x<span;x++)for(let y=-span;y<span;y++){
        const a=[x*tile,y*tile,-0.09],b=[(x+1)*tile,y*tile,-0.09],
          c=[(x+1)*tile,(y+1)*tile,-0.09],d=[x*tile,(y+1)*tile,-0.09];
        quad(a,b,c,d,(x+y)%2===0?[0.88,0.93,0.96]:[0.83,0.9,0.94]);
      }
      cylinder([0,0,0],[0.36,0,0],0.008,[0.79,0.29,0.28],8);
      cylinder([0,0,0],[0,0.36,0],0.008,[0.15,0.61,0.49],8);
      cylinder([0,0,0],[0,0,0.36],0.008,[0.22,0.44,0.86],8);
    }
    let azimuth=-1.0,elevation=0.53,zoom=2.30,drag=null,scene=null,focus=null,disposed=false;
    let targetTrail=[],tcpTrail=[];
    function draw(state, observedTargetTrail=targetTrail, observedTcpTrail=tcpTrail){
      if(!state||disposed||!Array.isArray(state.links_xyz_m))return;
      const points=state.links_xyz_m, target=state.target_xyz_m, tcp=state.tcp_xyz_m;
      if(points.length<8||!target||!tcp)return;
      if(!focus) {
        const base=points[0];
        focus=[0.45*base[0]+0.55*tcp[0],0.45*base[1]+0.55*tcp[1],Math.max(0.22,0.5*(base[2]+tcp[2]))];
      }
      scene=state;
      targetTrail=observedTargetTrail;tcpTrail=observedTcpTrail;
      const bounds=canvas.getBoundingClientRect();
      if(bounds.width<2||bounds.height<2)return;
      const ratio=Math.min(window.devicePixelRatio||1,2);
      const width=Math.round(bounds.width*ratio),height=Math.round(bounds.height*ratio);
      // Resizing the drawing buffer on every frame can stutter on laptops.
      if(canvas.width!==width||canvas.height!==height){
        canvas.width=width;canvas.height=height;
      }
      gl.viewport(0,0,canvas.width,canvas.height);
      gl.clearColor(0.89,0.95,0.97,1);
      gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
      vertices.length=0;
      floor();
      const root=points[0];
      cylinder([root[0],root[1],-0.075],plus(root,[0,0,0.035]),0.085,[0.23,0.38,0.48],18);
      // Each segment connects actual MuJoCo body origins and attachment site.
      // Surface geometry is deliberately a schematic, not the CAD mesh.
      for(let i=1;i<points.length;i++){
        const thickness=i<4?0.058:i<7?0.042:0.024;
        const colour=i===1?[0.29,0.48,0.58]:(i%2===0?[0.72,0.81,0.86]:[0.35,0.56,0.66]);
        cylinder(points[i-1],points[i],thickness,colour,14);
        sphere(points[i],i<6?0.058:0.045,[0.25,0.43,0.54],12,8);
      }
      // Measured paths are taken only from MuJoCo API snapshots.
      for (let i=1;i<targetTrail.length;i++)
        cylinder(targetTrail[i-1],targetTrail[i],0.004,[0.94,0.52,0.24],6);
      for (let i=1;i<tcpTrail.length;i++)
        cylinder(tcpTrail[i-1],tcpTrail[i],0.004,[0.12,0.64,0.50],6);
      sphere(target,0.035,[1.0,0.47,0.21],16,12);
      sphere(tcp,0.026,[0.07,0.73,0.57],14,10);
      const distance=Math.hypot(...minus(target,tcp));
      if(distance>0.005)cylinder(tcp,target,0.005,[0.85,0.55,0.33],8);
      const eye=plus(focus,[zoom*Math.cos(elevation)*Math.cos(azimuth),
        zoom*Math.cos(elevation)*Math.sin(azimuth),zoom*Math.sin(elevation)]);
      const vp=multiply(perspective(Math.PI/3,canvas.width/canvas.height,0.05,18),lookAt(eye,focus));
      gl.uniformMatrix4fv(matrix,false,vp);
      gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
      gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(vertices),gl.DYNAMIC_DRAW);
      const stride=9*4;
      for(let i=0;i<3;i++){
        gl.enableVertexAttribArray(i);
        gl.vertexAttribPointer(i,3,gl.FLOAT,false,stride,i*3*4);
      }
      gl.drawArrays(gl.TRIANGLES,0,vertices.length/9);
    }
    canvas.addEventListener("pointerdown",event=>{
      drag=[event.clientX,event.clientY];canvas.setPointerCapture(event.pointerId);
    });
    canvas.addEventListener("pointermove",event=>{
      if(!drag)return;
      azimuth+=(event.clientX-drag[0])*0.010;
      elevation=Math.max(0.10,Math.min(1.48,elevation+(event.clientY-drag[1])*0.009));
      drag=[event.clientX,event.clientY];draw(scene);
    });
    canvas.addEventListener("pointerup",()=>{drag=null;});
    canvas.addEventListener("pointercancel",()=>{drag=null;});
    canvas.addEventListener("wheel",event=>{
      event.preventDefault();zoom=Math.max(0.85,Math.min(4,zoom*Math.exp(event.deltaY*0.001)));
      draw(scene);
    },{passive:false});
    window.addEventListener("resize",()=>draw(scene));
    canvas.addEventListener("webglcontextlost",event=>{event.preventDefault();disposed=true;canvas.hidden=true;document.getElementById("state-view").hidden=false;});
    return {render:draw,available:true};
  }
  window.AcademyWebGLViewer={create};
})();