// LCG07 "The World Within": every frame is a pure function of time t (seconds).
import * as THREE from 'three';
const V=(x,y,z)=>new THREE.Vector3(x,y,z), {sin,cos,PI,max,min,abs,tan,atan,exp,log,floor,hypot}=Math;
export const DUR=88;
let NOW=0;                                         // story time in seconds; state() works in scene time
const clamp=(x,a=0,b=1)=>min(b,max(a,x)), ss=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)}, mix=(a,b,k)=>a+(b-a)*k;
const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};

// ---------- layout constants ----------
const PLOT={x:16,z:14,h:8};                        // the empty plot (centre, half size)
const TEX=V(3,8.6,-120), HALLZ=-210;
const SW=9,SH=16,CELLS=271,PITCH=SW/CELLS;         // monitor screen, in monitor units
const FP=50*PI/180, H0=SW*9/16;                    // wallpaper camera fov; screen slice that fills 16:9
const WPOS=V(0,40,112), WLOOK=V(0,0,26), WDIR=WLOOK.clone().sub(WPOS).normalize();

// ---------- shared uniforms ----------
const U={uT:{value:0},uLit:{value:1},uWave:{value:0},uRise:{value:0},uPlotLit:{value:0},uFog:{value:.006},
  uFogC:{value:new THREE.Color(.006,.011,.026)},uPlotC:{value:new THREE.Vector2(PLOT.x,PLOT.z)},uDim:{value:1},uCol:{value:0}};
const u=(o={})=>({...U,...o});
const PXU={value:1080};
const COMMON=`uniform float uT,uLit,uWave,uRise,uPlotLit,uFog,uDim,uCol;uniform vec3 uFogC;uniform vec2 uPlotC;
float h1(float n){return fract(sin(n)*43758.5453);}float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
const vec3 COOL=vec3(.42,.66,1.);const vec3 GOLD=vec3(1.,.56,.16);
float wave(vec2 p){float d=distance(p,uPlotC);return (1.-smoothstep(uWave-14.,uWave,d))*step(.01,uWave);}
float ring(vec2 p){float d=distance(p,uPlotC)-uWave;return exp(-d*d*.03)*step(.01,uWave);}
vec3 fogit(vec3 c,vec3 w){float d=distance(w,cameraPosition);return mix(uFogC,c*uDim,exp(-d*uFog));}
`;

// ---------- instanced solids: buildings, stone, slabs ----------
const solidMat=new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:u(),
vertexShader:COMMON+`attribute vec3 aS;attribute vec3 aP;attribute vec4 aK;varying vec3 vW,vN,vL;flat varying vec4 vK;flat varying vec3 vS;varying float vUp;
void main(){vec3 s=aS;float up=1.;if(aK.x>2.5&&aK.x<3.5){up=smoothstep(aK.z,aK.z+.45,uRise);s.y*=max(up,.0001);}float dy=0.;if(aK.x>4.5){up=smoothstep(aK.z,aK.z+.3,uCol);if(aK.x<5.5)s.y*=max(up,.0001);else dy=(1.-up)*9.;}vUp=up;
vec3 p=position*s+aP+vec3(0.,dy,0.);vL=position*s;vS=s;vK=aK;vN=normal;vec4 w=modelMatrix*vec4(p,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
fragmentShader:COMMON+`varying vec3 vW,vN,vL;flat varying vec4 vK;flat varying vec3 vS;varying float vUp;
void main(){float k=vK.x;if(((k>2.5&&k<3.5)||k>4.5)&&vUp<.004)discard;
vec3 n=normalize(vN);vec3 v=normalize(cameraPosition-vW);v.y=abs(v.y);
float key=max(dot(n,normalize(vec3(-.5,.75,.6))),0.);float fres=pow(1.-min(abs(dot(n,v)),1.),4.);
float wv=wave(vW.xz);vec3 c;float h=vL.y;float top=vS.y-h;
if(k<.5||(k>2.5&&k<3.5)){ // glass building with OLED-pixel windows
 c=vec3(.006,.011,.024)+vec3(.010,.019,.040)*key+vec3(.05,.10,.20)*fres*.6;
 if(abs(n.y)<.5){float hx=abs(n.x)>.5?vL.z:vL.x;vec2 g=vec2(hx/.42,h/.5);vec2 id=floor(g),f=fract(g)-.5;
  float fw=max(fwidth(g.x),fwidth(g.y));float r=h2(id+vK.y*57.);float on=step(.46,r);
  float m=(1.-smoothstep(.36-fw,.36+fw,abs(f.x)))*(1.-smoothstep(.30-fw,.30+fw,abs(f.y)));m=mix(m,.42,smoothstep(.5,1.4,fw));
  float tw=.75+.25*sin(uT*.8+r*40.);vec3 wc=mix(COOL,vec3(.85,.92,1.),h1(r*91.));
  float lit=k<.5?uLit*(1.+.9*wv):uPlotLit;if(k>2.5)wc=mix(wc,GOLD,step(.45,h1(r*37.))*.9+.1);
  c+=wc*on*m*tw*lit*(.35+.9*h1(r*13.));
  c+=COOL*.30*(1.-smoothstep(0.,.16,top))*(k<.5?uLit*(1.+wv):1.);
  if(k>2.5){c+=GOLD*(1.-min(uPlotLit,1.))*(1.-smoothstep(0.,.12,top))*1.2;c+=GOLD*exp(-h*1.2)*.25;}
 }else{c+=vec3(.003,.006,.013);vec2 e=vS.xz*.5-abs(vL.xz);float ed=1.-smoothstep(.03,.10,min(e.x,e.y));c+=(k<.5?COOL*uLit*(.5+.5*wv):mix(COOL,GOLD,.8))*ed*.55;}
}else if(k<1.5){ // lit stone
 float l=.10+.55*exp(-h*.28)+.18*key;c=vec3(.62,.76,1.)*l*.72*(.30+.55*uLit*(1.+.4*wv));c+=vec3(.3,.5,1.)*fres*.2*uLit;
 if(n.y>.5)c*=.55;
}else if(k<2.5){ // dark polished slab with a thin light edge
 c=vec3(.007,.011,.022)+vec3(.010,.018,.036)*key+vec3(.1,.18,.36)*fres*.5;
 if(n.y>.5){vec2 e=vS.xz*.5-abs(vL.xz);c+=COOL*(1.-smoothstep(.03,.09,min(e.x,e.y)))*vK.w;}else c+=COOL*(1.-smoothstep(.02,.12,top))*vK.w;
}else if(k>4.5){ // colonnade raised by the light
 float l=k<5.5?.07+.34*exp(-h*.30)+.24*key:.10+.26*key;c=vec3(.56,.72,1.)*l*.62;c+=GOLD*exp(-h*1.1)*.26*(k<5.5?1.:0.);c+=GOLD*(1.-vUp)*.5;c+=COOL*fres*.25;
}else{ // slim light
 vec3 cc=vec3(.31,.48,1.);
 float edge=abs(n.y)<.5?1.:.6;c=cc*(.05+.75*exp(-h*.22)+.10*fres)*edge*vK.w;
}
if(k<1.5)c+=GOLD*ring(vW.xz)*.10;
gl_FragColor=vec4(fogit(c,vW),1.);}`});
const boxG=new THREE.BoxGeometry(1,1,1).translate(0,.5,0), colG=new THREE.CylinderGeometry(.42,.5,1,20,1).translate(0,.5,0);
const inst=(geo,n,attrs)=>{const g=new THREE.InstancedBufferGeometry();g.index=geo.index;g.attributes={...geo.attributes};g.instanceCount=n;
  for(const[k,a,s]of attrs)g.setAttribute(k,new THREE.InstancedBufferAttribute(new Float32Array(a),s));return g};
function solids(list,geo=boxG){ // {x,y,z,w,h,d,k,s,dl,e}
  const S=[],P=[],K=[];for(const b of list){S.push(b.w,b.h,b.d);P.push(b.x,b.y||0,b.z);K.push(b.k||0,b.s||0,b.dl||0,b.e??1)}
  const m=new THREE.Mesh(inst(geo,list.length,[['aS',S,3],['aP',P,3],['aK',K,4]]),solidMat);m.frustumCulled=false;return m}

// ---------- light strips: streets, blueprint, links ----------
const quadG=new THREE.PlaneGeometry(1,1).rotateX(-PI/2).translate(.5,0,0);
function strips(list,o={}){
  const mat=new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,
  uniforms:u({uReveal:{value:2},uGain:{value:1},uGold:{value:0},uFlow:{value:1},...o}),
  vertexShader:`attribute vec3 aA,aB,aM;varying vec2 vU;varying vec3 vW,vM;varying float vLen;void main(){vec3 d=aB-aA;float L=length(d);vec3 t=d/L;
  vec3 n=aM.x<0.?vec3(0.,1.,0.):abs(t.y)>.9?vec3(1.,0.,0.):normalize(cross(t,vec3(0.,1.,0.)));vec3 p=aA+t*(position.x*L)+n*position.z*abs(aM.x);vU=vec2(position.x,position.z*2.);vLen=L;vM=aM;
  vec4 w=modelMatrix*vec4(p,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:COMMON+`uniform float uReveal,uGain,uGold,uFlow;varying vec2 vU;varying vec3 vW,vM;varying float vLen;
  void main(){float r=smoothstep(vM.y,vM.y+.4,uReveal);if(vU.x>r)discard;float a=exp(-vU.y*vU.y*5.);
  float x=vU.x*vLen;float f=fract(x*.055-uT*.22*(vM.z>.5?1.:-1.)+vM.z*7.);float pulse=smoothstep(.86,1.,f)*uFlow;
  float wv=wave(vW.xz);vec3 c=mix(COOL,GOLD,max(uGold,wv*.85));float d=distance(vW,cameraPosition);
  gl_FragColor=vec4(c*uGain*a*(.38+1.9*pulse+wv*.7)*exp(-d*uFog)*uDim,1.);}`});
  const A=[],B=[],M=[];for(const l of list){A.push(...l.a);B.push(...l.b);M.push(l.w||.2,l.dl||0,l.s??.3)}
  const m=new THREE.Mesh(inst(quadG,list.length,[['aA',A,3],['aB',B,3],['aM',M,3]]),mat);m.frustumCulled=false;m.renderOrder=3;return m}

// ---------- ground: a floor of pixels ----------
const ground=(w,d,x,z,R=400)=>{
  const mat=new THREE.ShaderMaterial({transparent:true,uniforms:u({uA:{value:.86},uR:{value:R}}),
  vertexShader:`varying vec3 vW;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:COMMON+`uniform float uA,uR;varying vec3 vW;float bar(float x,float fw){return 1.-smoothstep(.05,.10+fw,abs(x));}
  void main(){if(length(vW.xz)>uR)discard;vec2 g=vW.xz/.5;vec2 f=fract(g)-.5,id=floor(g);float fw=max(fwidth(g.x),fwidth(g.y));
  float r=h2(id);vec3 b=vec3(bar(f.x+.27,fw),bar(f.x,fw),bar(f.x-.27,fw))*(1.-smoothstep(.30,.40+fw,abs(f.y)));
  vec3 rgb=(b.r+b.g+b.b)*mix(vec3(.24,.42,1.),vec3(.60,.80,1.),h1(r*17.));
  float fade=1.-smoothstep(.15,.9,fw);float glow=.018+.10*step(.94,r)*(.6+.4*sin(uT*1.3+r*90.));
  vec2 q=abs(vW.xz-uPlotC);float hole=step(max(q.x,q.y),8.)*(1.-min(uPlotLit+uRise,1.));
  vec3 c=vec3(.004,.007,.016)+(rgb*fade*glow*2.2+COOL*.012*(1.-fade))*(.4+.6*uLit+wave(vW.xz)*.8);
  c=mix(c,vec3(.0008,.001,.002),hole);c+=GOLD*ring(vW.xz)*.12;
  vec3 v=normalize(cameraPosition-vW);float a=mix(uA,.62,pow(1.-min(abs(v.y),1.),3.));
  gl_FragColor=vec4(fogit(c,vW),a);}`});
  const m=new THREE.Mesh(new THREE.PlaneGeometry(w,d).rotateX(-PI/2),mat);m.position.set(x,0,z);m.renderOrder=1;return m};

// ---------- golden thread ----------
const threadMat=()=>new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:u({uH:{value:0},uL:{value:1},uG:{value:1}}),
vertexShader:`varying vec2 vU;varying vec3 vW;void main(){vU=uv;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
fragmentShader:COMMON+`uniform float uH,uL,uG;varying vec2 vU;varying vec3 vW;void main(){if(vU.x>uH)discard;float d=(uH-vU.x)*uL;float a=.35+1.6*exp(-d/7.);
float f=.8+.2*sin(vU.x*uL*2.-uT*6.);gl_FragColor=vec4(GOLD*a*f*1.7*uG*exp(-distance(vW,cameraPosition)*uFog*.5),1.);}`});
function tube(curve,seg,r){const m=new THREE.Mesh(new THREE.TubeGeometry(curve,seg,r,6,false),threadMat());m.material.uniforms.uL.value=curve.getLength();m.frustumCulled=false;m.renderOrder=4;m.userData.c=curve;return m}
const thread=(pts,r=.09)=>{const c=new THREE.CatmullRomCurve3(pts,false,'centripetal');c.arcLengthDivisions=600;return tube(c,500,r)};
const glowTex=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d'),g=x.createRadialGradient(64,64,0,64,64,64);
  for(let i=0;i<=24;i++){const q=i/24;g.addColorStop(q,`rgba(255,255,255,${(Math.exp(-q*q*14)*.7+.3*(1-q)**4).toFixed(4)})`)}x.fillStyle=g;x.fillRect(0,0,128,128);return new THREE.CanvasTexture(c)})();
const spark=(s,col=[1,.6,.2],g=3)=>{const m=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,color:new THREE.Color(col[0]*g,col[1]*g,col[2]*g),blending:THREE.AdditiveBlending,depthWrite:false,depthTest:false,transparent:true}));m.scale.setScalar(s);m.renderOrder=5;return m};

// ---------- drifting information particles ----------
function motes(n,box,seed,size=1){const r=rng(seed),P=[],S=[];for(let i=0;i<n;i++){P.push(box[0]+r()*box[1],box[2]+Math.pow(r(),1.8)*box[3],box[4]+r()*box[5]);S.push(r())}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('aR',new THREE.Float32BufferAttribute(S,1));
  const m=new THREE.Points(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:u({uPx:PXU,uS:{value:size}}),
  vertexShader:`attribute float aR;uniform float uT,uPx,uS,uFog;varying float vA;void main(){vec3 p=position;p.y+=mod(uT*(.15+.35*aR)+aR*9.,9.)-4.;p.x+=sin(uT*.3+aR*50.)*.8;vec4 mv=modelViewMatrix*vec4(p,1.);
   float d=max(-mv.z,.1);gl_PointSize=clamp(uPx*uS*(.05+.08*aR)*projectionMatrix[1][1]/d,uPx*.0012,uPx*.012);vA=(.35+.65*fract(aR*31.))*smoothstep(1.,6.,d)*exp(-d*uFog)*smoothstep(-.2,1.,p.y);gl_Position=projectionMatrix*mv;}`,
  fragmentShader:`varying float vA;void main(){float d=length(gl_PointCoord-.5);gl_FragColor=vec4(vec3(.55,.75,1.)*(1.-smoothstep(0.,.5,d))*vA*1.1,1.);}`}));m.frustumCulled=false;m.renderOrder=4;return m}

// ================= WORLD =================
const world=new THREE.Scene();world.background=U.uFogC.value;
const grp=()=>{const g=new THREE.Group();world.add(g);return g};
const mirror=(parent,...ms)=>{for(const m of ms){const c=new THREE.Mesh(m.geometry,m.material);c.scale.y=-1;c.frustumCulled=false;c.renderOrder=-1;parent.add(c,m)}};
const basic=(r,g,b)=>new THREE.MeshBasicMaterial({color:new THREE.Color(r,g,b),side:THREE.DoubleSide});

// --- city ---
const city=grp();{
  const r=rng(11),B=[],L=[];
  for(let i=-8;i<8;i++)for(let j=-8;j<8;j++){
    let x=i*8+4;const z=j*8+2,ave=abs(x)<5;if(ave)x=Math.sign(x)*5.6;if(hypot(x,z)>61)continue;
    if(abs(x-PLOT.x)<PLOT.h+2&&abs(z-PLOT.z)<PLOT.h+2)continue;if(abs(x)<20&&z<-4&&z>-32)continue;
    const back=clamp((26-z)/80),front=z>20||(ave&&z>-3);const H=front?(x>7&&x<28&&z<36?.6+r()*.7:1+r()*1.6):2+r()*3.2+back*back*12*r()+back*3;
    const w=ave?3.4:4.2+r()*1.6,d=4.2+r()*1.6,s=r();const px=x+(ave?0:(r()-.5)*.6),pz=z+(r()-.5)*.6;
    B.push({x:px,z:pz,w:w+.7,h:.3,d:d+.7,k:2,e:.35});
    const t=r();
    if(t<.35){B.push({x:px,y:.3,z:pz,w,h:H,d,s});B.push({x:px,y:.3+H,z:pz,w:w*.66,h:H*.4+.4,d:d*.66,s:s+.1})}
    else if(t<.65){B.push({x:px-w*.24,y:.3,z:pz,w:w*.5,h:H*1.15,d,s});B.push({x:px+w*.27,y:.3,z:pz,w:w*.44,h:H*.7,d:d*.8,s:s+.2})}
    else if(t<.85){B.push({x:px,y:.3,z:pz,w,h:H*.7,d,s});B.push({x:px,y:.3+H*.7+.35,z:pz,w:w*1.06,h:.25,d:d*1.06,k:2,e:.9})}
    else{B.push({x:px,y:.3,z:pz,w:w*.8,h:H*.5,d:d*.8,s});for(const a of[-1,1])B.push({x:px+a*w*.42,y:.3,z:pz,w:.5,h:H*.9,d:d*.9,k:2,e:.6})}
  }
  // streets, broken where the plot and the central hall stand
  const seg=(a,b,s,w=.34)=>L.push({a,b,w,s});
  for(let i=-7;i<=7;i++){const c=i*8,m=Math.sqrt(max(0,62*62-c*c));if(i===0)continue;
    if(c===16){seg([c,.06,-m],[c,.06,-32],.3);seg([c,.06,-4],[c,.06,6],.8);seg([c,.06,22],[c,.06,m],.7)}
    else if(abs(c)<20){seg([c,.06,-m],[c,.06,-32],.3);seg([c,.06,-4],[c,.06,m],.8)}else seg([c,.06,-m],[c,.06,m],(i&1)?.3:.8);}
  for(let j=-7;j<=7;j++){const c=j*8-2,m=Math.sqrt(max(0,62*62-c*c));
    if(c===14){seg([-m,.06,c],[8,.06,c],.3);seg([24,.06,c],[m,.06,c],.7)}
    else if(c<-4&&c>-32){seg([-m,.06,c],[-20,.06,c],.3);seg([20,.06,c],[m,.06,c],.8)}else seg([-m,.06,c],[m,.06,c],(j&1)?.3:.8);}
  for(const x of[-2.2,2.2])seg([x,.06,60],[x,.06,-2],.8,.3);
  // central hall: an invented building, an open colonnade the avenue runs through
  const S=[],C=[],Z=-17;
  [[34,.5,22],[31,.5,19.5],[28.5,.5,17.5]].forEach(([w,h,d],i)=>{for(const a of[-1,1])S.push({x:a*(w/4+1.1),y:i*.5,z:Z,w:w/2-2.2,h,d,k:1})});
  for(const a of[-1,1]){for(let i=0;i<6;i++)for(const zz of[Z+7.4,Z-7.4])C.push({x:a*(3+i*2.05),y:1.5,z:zz,w:.95,h:6.4,d:.95,k:1});
    S.push({x:a*8.6,y:1.5,z:Z,w:9.2,h:6.4,d:11.6,s:.33+a*.1});}
  S.push({x:0,y:7.9,z:Z,w:29,h:.7,d:18,k:1},{x:0,y:8.6,z:Z,w:28,h:.35,d:17,k:2,e:1.6});
  for(let i=0;i<9;i++)for(const zz of[Z+4.6,Z-4.6])C.push({x:-7.2+i*1.8,y:8.9,z:zz,w:.6,h:3.2,d:.6,k:1});
  S.push({x:0,y:8.9,z:Z,w:12.8,h:3.2,d:6.8,s:.7},{x:0,y:12.1,z:Z,w:17,h:.5,d:11.4,k:1},{x:0,y:12.6,z:Z,w:9,h:1.3,d:6,k:1},{x:0,y:13.9,z:Z,w:9.6,h:.25,d:6.6,k:2,e:2},{x:0,y:14.1,z:Z,w:.35,h:7,d:.35,k:4,s:2,e:2.2});
  mirror(city,solids(B),solids(S),solids(C,colG));city.add(strips(L));
  city.userData.g=ground(700,700,0,0,400);city.add(city.userData.g,motes(1500,[-62,124,1,26,-62,124],5));
  // plot edge: a faint outline, so the empty site reads as deliberate
  const h=PLOT.h-.15,x0=PLOT.x-h,x1=PLOT.x+h,z0=PLOT.z-h,z1=PLOT.z+h;
  city.userData.edge=strips([[x0,z0,x1,z0],[x1,z0,x1,z1],[x1,z1,x0,z1],[x0,z1,x0,z0]].map(e=>({a:[e[0],.08,e[1]],b:[e[2],.08,e[3]],w:.4,s:.4})),{uGold:{value:1}});city.add(city.userData.edge);
}
// --- the project that fills the plot ---
const proj=new THREE.Group();city.add(proj);{
  const P=PLOT,F=[[-4.6,-4.2,4.4,5,9.5,.0],[1.2,-4.8,4.6,4,13,.12],[5.4,.2,3,6.4,7,.24],[-5,2.6,3.4,4.6,5.5,.34],[.2,.2,3.6,3.2,3.2,.42]],B=[],L=[];
  for(const[x,z,w,d,h,dl]of F){const X=P.x+x,Z=P.z+z;B.push({x:X,z:Z,w,d,h,k:3,s:dl+.3,dl},{x:X,z:Z,w:w+.8,d:d+.8,h:.25,k:3,s:.5});
    const a=X-w/2,b=X+w/2,c=Z-d/2,e=Z+d/2,q=.25+dl;for(const l of[[a,c,b,c],[b,c,b,e],[b,e,a,e],[a,e,a,c]])L.push({a:[l[0],.12,l[1]],b:[l[2],.12,l[3]],w:.3,dl:q,s:.2});
    for(const[u1,v1]of[[a,c],[b,c],[b,e],[a,e]])L.push({a:[u1,.1,v1],b:[u1,h*.35,v1],w:.14,dl:q+.2,s:.2});}
  for(let i=-3;i<=3;i++){L.push({a:[P.x-7.6,.1,P.z+i*2.4],b:[P.x+7.6,.1,P.z+i*2.4],w:.09,dl:abs(i)*.05,s:.2},{a:[P.x+i*2.4,.1,P.z-7.6],b:[P.x+i*2.4,.1,P.z+7.6],w:.09,dl:abs(i)*.05+.05,s:.2})}
  proj.userData.bp=strips(L,{uGold:{value:1},uFlow:{value:0}});proj.add(proj.userData.bp);mirror(proj,solids(B));
  // the team: nine people, each taking a position on the plan
  const pos=[[-1.8,5.6],[1.6,6],[-6.6,6.2],[4.2,5.4],[6.7,5.4],[-1.9,2.7],[2.7,-1.4],[-1.7,-1.6],[2.9,2.6]];
  const body=new THREE.CylinderGeometry(.2,.46,1.35,16).translate(0,.68,0),hd=new THREE.SphereGeometry(.34,18,12).translate(0,1.78,0);
  const pm=new THREE.ShaderMaterial({uniforms:u(),vertexShader:`varying vec3 vN,vW;varying float vH;void main(){vN=mat3(modelMatrix)*normal;vH=position.y;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader:COMMON+`varying vec3 vN,vW;varying float vH;void main(){vec3 n=normalize(vN),v=normalize(cameraPosition-vW);float f=pow(1.-clamp(dot(n,v),0.,1.),2.);float k=max(dot(n,normalize(vec3(-.5,.75,.6))),0.);
    gl_FragColor=vec4(fogit(vec3(.70,.82,1.)*(.10+.42*k)+vec3(.4,.65,1.)*f*.45+GOLD*exp(-vH*3.)*.5,vW),1.);}`});
  proj.userData.team=pos.map(([x,z],i)=>{const g=new THREE.Group();g.add(new THREE.Mesh(body,pm),new THREE.Mesh(hd,pm));g.userData={to:V(P.x+x,.15,P.z+z),from:V(P.x+x*1.1-16-i*1.3,.15,P.z+11+(i%3)*1.2),d:i*.055};proj.add(g);return g});
  const K=[];for(const[a,b]of[[0,1],[0,5],[1,8],[3,8],[3,4],[2,0],[5,7],[6,8],[6,7],[5,8]])K.push({a:[P.x+pos[a][0],1.2,P.z+pos[a][1]],b:[P.x+pos[b][0],1.2,P.z+pos[b][1]],w:.16,dl:K.length*.05,s:.8});
  proj.userData.links=strips(K);proj.add(proj.userData.links);
}
// --- golden thread: into the city, to the plot, then out to the contract ---
const t1=thread([V(0,.35,26),V(0,.35,20),V(0,.35,15.4),V(1.4,.35,14.1),V(4,.35,14),V(7.4,.35,14)],.1);city.add(t1);
const t2=thread([V(7.4,.35,14),V(4,.35,13.8),V(1.2,.35,13.2),V(0,.35,11),V(0,.4,0),V(0,1.2,-10),V(0,1.6,-24),V(0,1.2,-40),V(0,.8,-62),V(0,.8,-90),V(0,.6,-108),V(3,1.2,-117),V(3,5,-119.6)],.1);world.add(t2);
const head=spark(5,[1,.55,.17],1.5),headCore=spark(1.5,[1,.8,.5],3.4);world.add(head,headCore);

// --- operations table around the same city ---
const table=grp();{
  const rim=(ri,ro,y,m)=>{const q=new THREE.Mesh(new THREE.RingGeometry(ri,ro,160).rotateX(-PI/2),m);q.position.y=y;return q};
  table.add(rim(63,63.5,.12,basic(.63,.99,1.5)),rim(63.5,74,.1,basic(.014,.022,.042)),rim(73.6,74,.16,basic(.9,.5,.14)));
  table.add(new THREE.Mesh(new THREE.CylinderGeometry(74,56,14,120,1,true).translate(0,-7,0),basic(.007,.011,.022)));
  const C=[];for(let i=0;i<28;i++){const a=i/28*2*PI;C.push({x:cos(a)*170,y:-70,z:sin(a)*170,w:9,h:190,d:9,k:2,e:0},{x:cos(a)*164,y:-70,z:sin(a)*164,w:.9,h:150,d:.9,k:4,s:2,e:1.6})}
  table.add(solids(C));const fl=new THREE.Mesh(new THREE.CircleGeometry(260,80).rotateX(-PI/2),basic(.004,.007,.015));fl.position.y=-70;table.add(fl);
}

// --- ribbon cable bridge + driver circuitry between district and plaza ---
const bridge=grp();{
  const c=new THREE.CatmullRomCurve3([V(-60,-6,-70),V(-30,9,-74),V(-8,18,-76),V(14,16.5,-78),V(36,6,-80),V(64,-8,-84)]);
  const n=120,W=9,pos=[],uv=[],idx=[];for(let i=0;i<=n;i++){const p=c.getPoint(i/n);for(const s of[-1,1]){pos.push(p.x,p.y,p.z+s*W/2);uv.push(i/n,(s+1)/2)}if(i<n){const a=i*2;idx.push(a,a+1,a+2,a+1,a+3,a+2)}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();
  const m=new THREE.Mesh(g,new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:u(),vertexShader:`varying vec2 vU;varying vec3 vW,vN;void main(){vU=uv;vN=normal;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
   fragmentShader:COMMON+`varying vec2 vU;varying vec3 vW,vN;void main(){float s=vU.y*26.;float f=abs(fract(s)-.5);float w=fwidth(s);float l=1.-smoothstep(.18,.22+w,f);float e=min(vU.y,1.-vU.y);
   vec3 c=vec3(.10,.055,.022)*(.5+.6*abs(normalize(vN).y))+vec3(.55,.30,.12)*l*.34;float p=smoothstep(.9,1.,fract(vU.x*3.-uT*.35+h1(floor(s))));c+=COOL*p*l*1.3;c*=smoothstep(0.,.02,e);
   gl_FragColor=vec4(fogit(c,vW),1.);}`}));bridge.add(m);
  const r=rng(4),B=[],L=[];for(let i=0;i<34;i++){const s=i&1?1:-1,x=s*(9+r()*34),z=-66-r()*44;if(hypot(x-3,z+120)<17)continue;const w=2+r()*5;B.push({x,z,w,d:2+r()*4,h:.5+r()*1.4,k:2,e:.5});
    L.push({a:[x,.06,z],b:[s*3.2,.06,z],w:.16,s:r()},{a:[s*3.2,.06,z],b:[s*3.2,.06,z-9],w:.16,s:.7})}
  for(let i=0;i<9;i++)if(i!==4){const x=-3.2+i*.8;L.push({a:[x,.06,-58],b:[x,.06,-104],w:.12,s:i/9})}
  mirror(bridge,solids(B));bridge.add(strips(L),ground(260,130,0,-126.5),motes(500,[-30,60,.5,16,-115,60],8));
}

// --- Texas plaza ---
const plaza=grp();
const TX=[[-103.04,36.5],[-100,36.5],[-100,34.56],[-99.2,34.3],[-98.6,34.15],[-98.1,34.13],[-97.95,33.9],[-97.2,33.85],[-96.9,33.95],[-96.6,33.85],[-95.9,33.87],[-95.5,33.9],[-95.2,33.95],[-94.5,33.65],[-94.04,33.55],[-94.04,31.99],[-93.8,31.6],[-93.55,31.2],[-93.7,30.6],[-93.72,30.1],[-93.85,29.7],[-94.7,29.35],[-95.1,29.1],[-95.9,28.6],[-96.5,28.35],[-97,27.95],[-97.3,27.5],[-97.4,26.9],[-97.2,26.3],[-97.15,25.95],[-97.6,25.88],[-98.2,26.05],[-98.8,26.35],[-99.15,26.5],[-99.3,26.9],[-99.5,27.5],[-99.85,27.8],[-100.3,28.3],[-100.65,28.95],[-100.8,29.25],[-101.4,29.77],[-102.3,29.88],[-102.7,29.7],[-102.85,29.35],[-103.15,28.98],[-104,29.3],[-104.5,29.65],[-104.9,30.55],[-105.4,30.85],[-106.2,31.47],[-106.53,31.78],[-106.62,32],[-103.06,32]]
  .map(([a,b])=>[(a+100.1)*.857*1.2,(b-31.2)*1.2]);
const inside=(x,y)=>{let c=false;for(let i=0,j=TX.length-1;i<TX.length;j=i++){const[a,b]=TX[i],[d,e]=TX[j];if((b>y)!==(e>y)&&x<(d-a)*(y-b)/(e-b)+a)c=!c}return c};
class Poly extends THREE.Curve{constructor(p){super();this.p=p;this.l=[0];for(let i=1;i<p.length;i++)this.l.push(this.l[i-1]+p[i].distanceTo(p[i-1]))}
  getPoint(t,o=V(0,0,0)){const L=this.l,s=clamp(t)*L[L.length-1];let i=1;while(i<L.length-1&&L[i]<s)i++;return o.lerpVectors(this.p[i-1],this.p[i],(s-L[i-1])/(L[i]-L[i-1]))}}
{
  const r=rng(77),T=[],S=[],D=[],st=.4;for(let x=-7;x<7;x+=st)for(let y=-7;y<7;y+=st)if(inside(x,y)){T.push(TEX.x+x,TEX.y+y,TEX.z);const a=r()*2*PI,q=4+r()*13;S.push(TEX.x+cos(a)*q,.1,TEX.z+sin(a)*q);D.push(r(),r(),.3+r()*r()*1.7)}
  const m=new THREE.Mesh(inst(new THREE.BoxGeometry(1,1,1),T.length/3,[['aT',T,3],['aS',S,3],['aD',D,3]]),new THREE.ShaderMaterial({uniforms:u({uA:{value:0},uX:{value:0}}),vertexShader:COMMON+`uniform float uA,uX;attribute vec3 aT,aS,aD;varying vec3 vN,vW,vL;varying vec3 vD;varying float vK;
   void main(){float k=smoothstep(aD.x*.6,aD.x*.6+.4,uA);vK=k;vec3 c=mix(aS,aT,k);c.x+=sin(k*3.1416)*(aD.y-.5)*8.;c.z+=sin(k*3.1416)*(aD.x-.5)*8.;c.y+=sin(k*3.1416)*2.;
   vec3 o=normalize(vec3(aT.x-3.,aT.y-6.,.6*(aD.y-.5))+.001);c+=o*uX*uX*(14.+12.*aD.y);c.z+=uX*uX*(aD.x-.5)*20.;
   float s=mix(.16,.34,k)*(1.-.75*uX);vec3 p=position*vec3(s,s,mix(s,aD.z,k));vL=position;vN=normal;vD=aD;vec4 w=vec4(c+p,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
   fragmentShader:COMMON+`uniform float uX;varying vec3 vN,vW,vL,vD;varying float vK;void main(){vec3 n=vN;float k=max(dot(n,normalize(vec3(-.5,.75,.6))),0.);float f=n.z>.5?1.:0.;
   float tw=.6+.4*sin(uT*1.4+vD.y*40.+vW.x*.5);vec3 c=vec3(.02,.04,.09)+COOL*(.10*k+f*(.10+.55*pow(vD.y,3.))*tw+.10*(1.-f));vec2 e=.5-abs(vL.xy);c+=COOL*f*(1.-smoothstep(.02,.12,min(e.x,e.y)))*.22;
   c=mix(GOLD*1.1,c,smoothstep(.5,1.,vK));gl_FragColor=vec4(fogit(c*(1.-.6*uX),vW),1.);}`}));m.frustumCulled=false;plaza.add(m);plaza.userData.blocks=m.material.uniforms;
  const line=tube(new Poly(TX.concat([TX[0]]).map(([x,y])=>V(TEX.x+x,TEX.y+y,TEX.z+.75))),700,.075);plaza.add(line);plaza.userData.line=line.material.uniforms;
  for(let i=0;i<3;i++){const R=11-i*1.6,q=new THREE.Mesh(new THREE.CylinderGeometry(R,R,.3,96).translate(0,.15+i*.3,0),basic(.010+.004*i,.017+.006*i,.036+.01*i));q.position.set(TEX.x,0,TEX.z);
    const e=new THREE.Mesh(new THREE.TorusGeometry(R,.045,6,128).rotateX(PI/2),i==2?basic(1.7,.95,.27):basic(.5,.8,1.2));e.position.set(TEX.x,.3+i*.3,TEX.z);plaza.add(q,e)}
  const B=[];for(let i=0;i<26;i++){const a=i/26*2*PI+.12;const x=TEX.x+cos(a)*24,z=TEX.z+sin(a)*24;if(abs(x)<7||z>TEX.z-4)continue;B.push({x,z,w:1,h:9+3*sin(i*2.3),d:1,k:2,e:.8},{x:x-cos(a)*.7,z:z-sin(a)*.7,w:.16,h:8,d:.16,k:4,s:2,e:1.3})}
  mirror(plaza,solids(B));plaza.add(motes(600,[-20,46,.5,18,-142,44],21));
}
// --- contract sheets (illustrative documents, no seals) ---
function sheetTex(lines,sub){const c=document.createElement('canvas');c.width=768;c.height=1024;const x=c.getContext('2d');x.fillStyle='#0b1730';x.fillRect(0,0,768,1024);x.strokeStyle='#8fb8ff';x.lineWidth=5;x.strokeRect(10,10,748,1004);
  x.fillStyle='#ffc56b';x.fillRect(64,92,90,10);x.fillStyle='#eaf2ff';x.font='600 74px Inter,Arial,sans-serif';lines.forEach((l,i)=>x.fillText(l,60,200+i*84));x.fillStyle='#9fbdf0';x.font='500 36px Inter,Arial,sans-serif';sub.forEach((l,i)=>x.fillText(l,62,210+lines.length*84+i*48));
  x.fillStyle='#3d5b91';for(let i=0;i<9;i++)x.fillRect(62,560+i*42,[620,560,600,420,0,610,580,640,300][i],12);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t}
const sheets=[0,1,2,3].map(i=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(4.5,6),new THREE.MeshBasicMaterial({map:i?sheetTex([['State contract'],['GSA Schedule'],['DUNS'],['Classification']][i],[]):sheetTex(['DIR-CPO-','5652'],['IT Staff Augmentation','Texas DIR / ITSAC']),side:THREE.DoubleSide,transparent:true}));m.renderOrder=6;world.add(m);return m});

// --- colonnade raised by the light, then the hall of credentials ---
const HX=[-8.4,-2.8,2.8,8.4], HT=[44.0,45.9,47.8,49.7];      // platform positions, story time each one lights
const hall=grp();{
  const B=[],C=[],L=[],T=[],r=rng(31);
  for(let i=0;i<11;i++)for(const q of[-1,1]){const z=-138-i*4.7,dl=i*.072;
    C.push({x:q*5.8,y:.5,z,w:1.25,h:8.4,d:1.25,k:5,dl});
    B.push({x:q*5.8,z,w:1.9,h:.5,d:1.9,k:5,dl},{x:q*5.8,y:8.9,z,w:1.8,h:.45,d:1.8,k:6,dl:dl+.12},{x:q*5.8,y:9.35,z:z-2.35,w:1.5,h:.8,d:4.6,k:6,dl:dl+.18});
    if(q>0&&i%2===0)B.push({x:0,y:10.15,z,w:13.4,h:.5,d:.9,k:6,dl:dl+.24});
    // clauses of the contract, writing themselves between the columns
    if(i<10)for(let k=0;k<7;k++)if(k!==3){const n=1.1+r()*1.9;T.push({a:[q*5.8,6.9-k*.72,z-.95],b:[q*5.8,6.9-k*.72,z-.95-n],w:-(k?.17:.34),dl:dl+.3+k*.03,s:.3})}}
  for(const q of[-1,1]){for(let i=0;i<8;i++)C.push({x:q*14.6,y:.6,z:-192-i*4.6,w:1.7,h:12,d:1.7,k:1});
    B.push({x:q*14.6,z:-208,w:4,h:.6,d:38,k:2,e:.8},{x:q*14.6,y:12.6,z:-208,w:3.4,h:1,d:38,k:1},{x:q*18.6,z:-208,w:.5,h:14,d:38,k:2,e:.3});L.push({a:[q*2.6,.06,-128],b:[q*2.6,.06,-198],w:.2,s:.3})}
  B.push({x:0,z:-228,w:38,h:16,d:.6,k:2,e:.4});for(let i=-7;i<=7;i++)B.push({x:i*2.1,z:-227.4,w:.1,h:13.5-abs(i)*.7,d:.1,k:4,e:.8});
  hall.userData.p=HX.map(x=>V(x,0,HALLZ));for(const p of hall.userData.p)B.push({x:p.x,z:p.z,w:4,h:.3,d:3.6,k:2,e:1.2},{x:p.x,y:.3,z:p.z,w:3,h:.9,d:2.6,k:2,e:1.5});
  mirror(hall,solids(B),solids(C,colG));const txt=strips(T,{uReveal:U.uCol,uFlow:{value:0},uGain:{value:1.25}});hall.add(strips(L),txt,ground(120,120,0,-201.6),motes(450,[-14,28,.5,12,-228,96],33));
  hall.userData.forks=HX.map(x=>{const m=thread([V(0,.12,-196),V(x*.25,.12,-199),V(x*.85,.12,-202.5),V(x,.12,-206),V(x,.12,-208.2)],.06);hall.add(m);return m.material.uniforms});
  // four objects, one per credential
  const cm=()=>new THREE.ShaderMaterial({uniforms:u({uHi:{value:0}}),side:THREE.DoubleSide,vertexShader:`varying vec3 vN,vW;void main(){vN=normalize(mat3(modelMatrix)*normal);vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader:COMMON+`uniform float uHi;varying vec3 vN,vW;void main(){vec3 n=normalize(vN),v=normalize(cameraPosition-vW);float f=pow(1.-min(abs(dot(n,v)),1.),2.);float k=max(dot(n,normalize(vec3(-.5,.75,.6))),0.);
    vec3 c=vec3(.02,.04,.09)+vec3(.26,.42,.82)*k*.42+COOL*f*.55;c*=.55+.75*uHi;c+=GOLD*f*uHi*.35;gl_FragColor=vec4(c,1.);}`});
  const lm=()=>new THREE.MeshBasicMaterial({color:0xffffff}),mk=f=>{const g=new THREE.Group(),m=cm(),l=lm();const box=(w,h,d,x,y,z,q=m)=>{const b=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),q);b.position.set(x,y,z);g.add(b);return b};const add=(geo,x,y,z,q=m)=>{const b=new THREE.Mesh(geo,q);b.position.set(x,y,z);g.add(b);return b};f(box,add,l);g.userData={m,l};hall.add(g);return g};
  const figure=(add,x,y,z,k,q)=>{add(new THREE.CylinderGeometry(.24*k,.52*k,1.3*k,20),x,y+.65*k,z,q);add(new THREE.SphereGeometry(.36*k,22,14),x,y+1.72*k,z,q)};
  hall.userData.o=[
    mk((box,add,l)=>{box(2.1,2.8,.12,0,0,0);[1.2,1.5,1.5,1.05].forEach((w,i)=>box(w,.09,.05,-.75+w/2,.95-i*.33,.08,l));const p=[];for(let i=0;i<=40;i++){const a=i/40;p.push(V(-.7+a*1.25,-.78+sin(a*19)*.17*(1-a*.6),.1))}add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p),90,.032,6),0,0,0,l)}),
    mk((box,add,l)=>{box(2.9,.22,1.7,0,-1.15,0);box(2.6,.2,1.5,0,-.94,0);for(let i=0;i<5;i++)add(new THREE.CylinderGeometry(.13,.16,1.35,16),-1+i*.5,-.17,.5);box(2,1.35,.7,0,-.17,-.2);box(2.7,.2,1.5,0,.6,0);const t=new THREE.Shape([new THREE.Vector2(-1.4,0),new THREE.Vector2(1.4,0),new THREE.Vector2(0,.72)]);add(new THREE.ExtrudeGeometry(t,{depth:1.4,bevelEnabled:false}),0,.72,-.7);box(2.4,.05,.04,0,.6,.77,l)}),
    mk((box,add,l)=>{box(3.1,2,.14,0,0,0);add(new THREE.SphereGeometry(.27,24,16),-.85,.28,.12,l).scale.z=.3;add(new THREE.SphereGeometry(.5,28,16,0,PI*2,0,PI/2),-.85,-.5,.1,l).scale.set(1,.95,.18);[1.25,1.25,.8].forEach((w,i)=>box(w,.1,.05,.1+w/2,.38-i*.36,.09,l))}),
    mk((box,add)=>{figure(add,0,-1.2,.35,1.12);figure(add,-.95,-1.2,-.2,.92);figure(add,.95,-1.2,-.2,.92)})];
  hall.userData.o.forEach((o,i)=>o.position.set(HX[i],3.05,HALLZ));
}
const t3=thread([V(3,5,-119.6),V(3,4,-126),V(0,1.2,-134),V(0,.6,-150),V(0,.5,-175),V(0,.4,-190),V(0,.2,-196)],.08);world.add(t3);

// ================= pixel layer the camera flies through =================
const wrt=new THREE.WebGLRenderTarget(720,1280,{type:THREE.HalfFloatType,samples:4,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter});
const field=new THREE.Group();world.add(field);const PF=.15,FL=6.3;{
  const C=[];for(let x=-34;x<=34;x++)for(let y=-20;y<=20;y++)for(let c=0;c<3;c++)C.push(x,y,c);
  const m=new THREE.Mesh(inst(new THREE.BoxGeometry(1,1,1),C.length/3,[['aC',C,3]]),new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{uMap:{value:wrt.texture}},vertexShader:`attribute vec3 aC;uniform sampler2D uMap;varying vec3 vC,vL,vN;
   void main(){vec2 uv=.5+aC.xy*${PITCH.toFixed(6)}/vec2(9.,16.);vec3 t=textureLod(uMap,uv,1.4).rgb;t=t/(1.+t*.25);vC=t*.78*(.75+.25*aC.z)+vec3(.006,.012,.03);vL=position;vN=normal;float dp=1.2+fract(sin(dot(aC.xy,vec2(12.9,78.2)))*437.)*2.6;
   vec3 p=position*vec3(.26,.80,1.)*vec3(${PF},${PF},dp)+vec3((aC.x+(aC.z-1.)*.31)*${PF},aC.y*${PF},-dp*.5);gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}`,
   fragmentShader:`varying vec3 vC,vL,vN;void main(){float f=abs(vN.z)>.5?1.:.62+.38*smoothstep(-.5,.5,vL.z);gl_FragColor=vec4(vC*f,1.);}`}));m.frustumCulled=false;field.add(m);
}

// ================= physical monitor (Phase00 desk) =================
const desk=new THREE.Scene();desk.background=new THREE.Color(.0035,.0045,.008);
const screenMat=new THREE.ShaderMaterial({uniforms:{uMap:{value:wrt.texture}},vertexShader:`varying vec2 vP;void main(){vP=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`uniform sampler2D uMap;varying vec2 vP;const vec2 S=vec2(9.,16.);const float P=${PITCH.toFixed(6)};
 vec3 px(vec2 g,vec3 t){vec2 f=fract(g+.5)-.5;float w=fwidth(g.x);float y=1.-smoothstep(.40-w*.5,.40+w*.5,abs(f.y));vec3 d=abs(vec3(f.x+.31,f.x,f.x-.31));vec3 m=1.-smoothstep(vec3(.13-w*.5),vec3(.13+w*.5),d);return t*dot(m,vec3(.75,1.,1.25))*y*mix(1.,1.75,smoothstep(.02,.1,w));}
 void main(){vec2 g=vP/P;float w=fwidth(g.x);vec3 a=texture2D(uMap,.5+vP/S).rgb;vec3 b=textureLod(uMap,.5+floor(g+.5)*P/S,1.4).rgb;b=b/(1.+b*.25);gl_FragColor=vec4(mix(px(g,b)+b*.03,a,smoothstep(.12,.34,w)),1.);}`});
const led=spark(.42,[1,.6,.2],1);{
  const std=(c,r,m=0)=>new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:m});
  const box=(w,h,d,x,y,z,mat)=>{const b=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat);b.position.set(x,y,z);desk.add(b);return b};
  desk.add(new THREE.Mesh(new THREE.PlaneGeometry(SW,SH),screenMat));
  const bz=std(0x0b0c0f,.45,.6),al=std(0x8a8f98,.32,.9);
  for(const s of[-1,1]){box(.22,SH+.44,.5,s*(SW/2+.11),0,-.18,bz);box(SW,.22,.5,0,s*(SH/2+.11),-.18,bz)}box(SW+.3,SH+.3,.5,0,0,-.5,bz);
  box(1.3,10,.5,0,-6.5,-1.3,al);box(6.4,.22,4.6,0,-11.4,-1,al);
  const wc=document.createElement('canvas');wc.width=1024;wc.height=512;const x=wc.getContext('2d'),r=rng(3);x.fillStyle='#4a2c1a';x.fillRect(0,0,1024,512);for(let i=0;i<900;i++){const y=r()*512;x.strokeStyle=`rgba(${r()<.5?'18,8,3':'150,92,52'},${.04+r()*.14})`;x.lineWidth=.5+r()*2;x.beginPath();x.moveTo(0,y);for(let k=0;k<=1024;k+=64)x.lineTo(k,y+sin(k*.006+i)*5+sin(k*.017+y)*2);x.stroke()}
  const wt=new THREE.CanvasTexture(wc);wt.colorSpace=THREE.SRGBColorSpace;wt.anisotropy=8;box(90,1,26,0,-12.02,2,new THREE.MeshStandardMaterial({map:wt,roughness:.42}));
  // wide monitor, asleep
  box(26,11.6,.6,-20.6,-1.5,-2.2,bz).rotation.y=.16;const w=new THREE.Mesh(new THREE.PlaneGeometry(25.4,11),std(0x07090f,.16,.5));w.position.set(-20.55,-1.5,-1.86);w.rotation.y=.16;desk.add(w);box(1.4,6,.6,-20.6,-9,-2.8,al);box(7,.22,4,-20.6,-11.4,-2.4,al);
  // webcam: the hand-off to LCG08
  const cg=new THREE.Group();const b=new THREE.Mesh(new THREE.CapsuleGeometry(.42,1.7,8,24).rotateZ(PI/2),std(0x14161b,.35,.5));const ln=new THREE.Mesh(new THREE.CylinderGeometry(.33,.33,.2,40).rotateX(PI/2),std(0x050608,.2,.6));ln.position.z=.38;
  const gl=new THREE.Mesh(new THREE.SphereGeometry(.24,32,20),std(0x0c1a38,.08,.7));gl.scale.z=.4;gl.position.z=.46;const rg=new THREE.Mesh(new THREE.TorusGeometry(.31,.02,10,48),al);rg.position.z=.49;led.position.set(.78,0,.5);cg.add(b,ln,gl,rg,led);cg.position.set(0,SH/2+.68,.05);desk.add(cg);
  desk.add(new THREE.HemisphereLight(0x4a5f8c,0x2a1a10,1.5));const pl=(c,i,x,y,z)=>{const l=new THREE.PointLight(c,i,0,1.6);l.position.set(x,y,z);desk.add(l)};
  pl(0x6fa0ff,150,1,-6,8);pl(0xffb066,420,22,14,18);pl(0x4d78ff,300,-28,14,10);pl(0x9cc0ff,60,-4,12,8);
  const wall=new THREE.Mesh(new THREE.PlaneGeometry(160,80),new THREE.ShaderMaterial({vertexShader:`varying vec2 vP;void main(){vP=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`varying vec2 vP;void main(){vec2 p=vP-vec2(2.,0.),q=vP-vec2(26.,14.);gl_FragColor=vec4(vec3(.004,.005,.009)+vec3(.012,.022,.052)*exp(-dot(p,p)*.004)+vec3(.05,.026,.010)*exp(-dot(q,q)*.004),1.);}`}));wall.position.z=-14;desk.add(wall);
}

// ================= camera tracks (cubic Hermite through keys) =================
const track=K=>{const n=K.length,get=k=>[...k.p,...k.l,k.f];
  const T=K.map((k,i)=>{if(i===0||i===n-1)return get(k).map(()=>0);const a=get(K[i-1]),b=get(k),c=get(K[i+1]),d0=k.t-K[i-1].t,d1=K[i+1].t-k.t;return b.map((v,j)=>{const p=(v-a[j])/d0,q=(c[j]-v)/d1;if(p*q<=0)return 0;const m=(p*d1+q*d0)/(d0+d1),L=2.6*min(abs(p),abs(q));return Math.sign(m)*min(abs(m),L)})});
  return t=>{t=clamp(t,K[0].t,K[n-1].t);let i=0;while(i<n-2&&t>K[i+1].t)i++;const a=K[i],b=K[i+1],h=b.t-a.t,s=(t-a.t)/h,s2=s*s,s3=s2*s,A=get(a),B=get(b);
   const o=A.map((v,j)=>(2*s3-3*s2+1)*v+(s3-2*s2+s)*h*T[i][j]+(3*s2-2*s3)*B[j]+(s3-s2)*h*T[i+1][j]);return{p:o.slice(0,3),l:o.slice(3,6),f:o[6]}}};
const wf=2*atan(tan(FP/2)*H0/SH)*180/PI, W=WPOS.toArray(),WL=WLOOK.toArray();
const camB=track([{t:6.7,p:W,l:WL,f:wf},{t:8.9,p:[-6,20,58],l:[4,0,14],f:32},{t:11.4,p:[-7,17,39],l:[5,0,9],f:39},{t:13.6,p:[-5,12.5,34],l:[4.5,1,6],f:40},{t:15,p:[0,3.2,7],l:[0,4,-20],f:46},{t:16.2,p:[0,3.2,-24],l:[0,4.6,-62],f:46},{t:17.4,p:[-.6,5,-60],l:[0,8.4,-110],f:46},
  {t:19,p:[-5.4,7.4,-90],l:[-1.2,8,-120],f:41},{t:20.6,p:[-4.8,7.3,-92],l:[-.8,7.9,-120],f:40},{t:21.4,p:[8.2,7.2,-91],l:[12.4,7.7,-120],f:41},{t:22.5,p:[9.4,7.5,-93],l:[13.2,7.7,-120],f:40},{t:24,p:[0,5,-124],l:[0,4.8,-160],f:48},{t:25.5,p:[0,4.2,-160],l:[0,4.4,-205],f:48},{t:26.9,p:[0,6,-187],l:[0,1.2,-210],f:42},{t:30.2,p:[0,5.7,-188.6],l:[0,1.2,-210],f:41}]);
const camC=track([{t:29.2,p:[-24,92,132],l:[0,-6,0],f:42},{t:31.7,p:[-6,27,51],l:[9,1.5,14],f:36},{t:36,p:[2,23,49],l:[9.4,2.6,14],f:35},{t:40.2,p:[10,20,46],l:[10.5,3,13],f:35},{t:42.2,p:[4,26,70],l:[4,1,18],f:30},{t:44.3,p:W,l:WL,f:wf}]);
// story time -> scene time
const W0=[[0,0],[5,5],[7.3,6.8],[9.4,8.7],[13,11.4],[17.2,13.6],[21,17.4],[24.2,20.2],[25.9,20.6],[28,21.4],[36,22.5],[41.4,25.5],[43.6,26.9],[53,29.4],[54.3,30.2],[59.6,31.7],[63.4,33.8],[67.4,36.2],[71.4,38.4],[75.4,40.2],[78,42.2],[80.4,44.3],[84.2,47.6],[88,51]];
const warp=(()=>{const f=track(W0.map(([T,t])=>({t:T,p:[t,0,0],l:[0,0,0],f:0})));return T=>f(T).p[0]})();
const wcam=new THREE.PerspectiveCamera(50,SW/SH,1,900);wcam.position.copy(WPOS);wcam.lookAt(WLOOK);
field.quaternion.copy(wcam.quaternion);field.position.copy(WPOS).addScaledVector(WDIR,-FL);
const cam=new THREE.PerspectiveCamera(40,16/9,.05,900);

// ================= post: cross-fade, pixel structure, bloom, grade =================
const rt=(s=0)=>new THREE.WebGLRenderTarget(4,4,{type:THREE.HalfFloatType,samples:s,depthBuffer:s>0});
const A=rt(4),Bt=rt(4),M=rt(),b1=rt(),b1b=rt(),b2=rt(),b2b=rt();
const fs=new THREE.Scene(),fc=new THREE.OrthographicCamera(-1,1,1,-1,0,1),fq=new THREE.Mesh(new THREE.PlaneGeometry(2,2));fq.frustumCulled=false;fs.add(fq);
const pass=(un,f)=>new THREE.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:un,vertexShader:`varying vec2 vU;void main(){vU=uv;gl_Position=vec4(position.xy,0.,1.);}`,fragmentShader:`varying vec2 vU;`+f});
const pMix=pass({a:{value:A.texture},b:{value:Bt.texture},k:{value:0},px:{value:0},n:{value:new THREE.Vector2()}},`uniform sampler2D a,b;uniform float k,px;uniform vec2 n;
 vec3 s(vec2 u){vec3 c=texture2D(a,u).rgb;if(k>0.)c=mix(c,texture2D(b,u).rgb,k);return min(c,vec3(12.));}
 void main(){vec3 c=s(vU);if(px>0.){vec2 g=(vU-.5)*n;vec2 q=floor(g+.5)/n+.5;vec2 h=.25/n;vec3 t=.25*(s(q+h)+s(q-h)+s(q+vec2(h.x,-h.y))+s(q+vec2(-h.x,h.y)));t=t/(1.+t*.25);
 vec2 f=fract(g+.5)-.5;float w=fwidth(g.x);float y=1.-smoothstep(.40-w*.5,.40+w*.5,abs(f.y));vec3 d=abs(vec3(f.x+.31,f.x,f.x-.31));vec3 m=1.-smoothstep(vec3(.13-w*.5),vec3(.13+w*.5),d);c=mix(c,t*dot(m,vec3(.75,1.,1.25))*y*mix(1.,1.75,smoothstep(.02,.1,w))+t*.03,px);}gl_FragColor=vec4(c,1.);}`);
const pDown=pass({a:{value:null},th:{value:0},d:{value:new THREE.Vector2()}},`uniform sampler2D a;uniform float th;uniform vec2 d;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++)for(int j=0;j<4;j++){c+=min(texture2D(a,vU+(vec2(float(i),float(j))-1.5)*d).rgb,vec3(6.));}c/=16.;float l=max(c.r,max(c.g,c.b));if(th>0.)c*=smoothstep(th*.5,th*1.6,l);gl_FragColor=vec4(c,1.);}`);
const pBlur=pass({a:{value:null},d:{value:new THREE.Vector2()}},`uniform sampler2D a;uniform vec2 d;void main(){vec3 c=texture2D(a,vU).rgb*.1964;c+=(texture2D(a,vU+d*1.41).rgb+texture2D(a,vU-d*1.41).rgb)*.2969;c+=(texture2D(a,vU+d*3.29).rgb+texture2D(a,vU-d*3.29).rgb)*.0945;c+=(texture2D(a,vU+d*5.18).rgb+texture2D(a,vU-d*5.18).rgb)*.0104;gl_FragColor=vec4(c,1.);}`);
const pOut=pass({a:{value:M.texture},b:{value:b1.texture},c:{value:b2.texture},fl:{value:0},fd:{value:1},asp:{value:1.78}},`uniform sampler2D a,b,c;uniform float fl,fd,asp;
 float r(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}
 void main(){vec3 x=texture2D(a,vU).rgb+texture2D(b,vU).rgb*.55+texture2D(c,vU).rgb*.75;x+=vec3(1.,.70,.36)*fl;vec2 q=(vU-.5)*vec2(asp,1.);x*=mix(1.,.55,smoothstep(.35,1.15,length(q)));x*=fd*1.25;
 x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);x=clamp(x,0.,1.);x=mix(x*12.92,1.055*pow(x,vec3(1./2.4))-.055,step(.0031308,x));x+=(r(gl_FragCoord.xy)-.5)/255.;gl_FragColor=vec4(x,1.);}`);

// ================= engine =================
export function create(canvas,w,h,dpr=1){
  const R=new THREE.WebGLRenderer({canvas,antialias:false,powerPreference:'high-performance',preserveDrawingBuffer:!!window.FILM});R.outputColorSpace=THREE.LinearSRGBColorSpace;let asp=w/h;
  const size=(w,h,dpr)=>{const x=floor(w*dpr),y=floor(h*dpr);asp=w/h;R.setPixelRatio(1);R.setSize(x,y,false);for(const q of[A,Bt,M])q.setSize(x,y);for(const q of[b1,b1b])q.setSize(max(1,x>>2),max(1,y>>2));for(const q of[b2,b2b])q.setSize(max(1,x>>4),max(1,y>>4));PXU.value=y;pOut.uniforms.asp.value=asp};size(w,h,dpr);
  const draw=(m,t)=>{fq.material=m;R.setRenderTarget(t);R.render(fs,fc)};
  const hv=()=>asp>16/9?SW/asp:H0;          // height of the screen slice that fills the view at the hand-over
  const setCam=(p,l,f,near=.3)=>{const wide=ss(17,30,f);let k=tan(f*PI/360)*mix(hv()/H0,1,wide);if(asp<1.5)k*=mix(1,min(2.1,1.5/asp),wide);cam.fov=2*atan(k)*180/PI;cam.aspect=asp;cam.near=near;cam.position.set(...p);cam.lookAt(...l);cam.updateProjectionMatrix()};

  function state(t){                         // the whole world at time t
    U.uT.value=NOW;U.uCol.value=clamp((t-22.9)/2.5,0,1.3);const C=t>29.7,gR=city.userData.g.material.uniforms.uR;
    U.uLit.value=C?mix(.30,1.0,ss(40.3,43,t)):.95;U.uWave.value=C?ss(40.2,43.2,t)*150:0;
    U.uRise.value=C?ss(36.2,38.6,t)*1.05:0;U.uPlotLit.value=C?ss(38.4,39.8,t)*1.25:0;
    city.visible=t<18||C;table.visible=C&&t<43.6;gR.value=C?mix(63.2,400,ss(41.2,43,t)):400;table.position.y=-ss(41.2,43.4,t)*90;
    bridge.visible=t>13&&t<25;plaza.visible=t>14.5&&t<25.2;hall.visible=t>20.5&&t<30.6;
    t1.visible=t<14.2;t2.visible=t>11.9&&t<24;t3.visible=t>21&&t<30.6;
    const h1=ss(8.2,11.2,t),h2=ss(12.2,18.6,t),h3=ss(22.6,27.6,t);t1.material.uniforms.uH.value=h1;t2.material.uniforms.uH.value=h2;t3.material.uniforms.uH.value=h3;
    const hp=C?V(mix(-8,PLOT.x-PLOT.h,ss(30.4,31.8,t)),.6,PLOT.z):t<12.2?t1.userData.c.getPointAt(h1):t<22.6?t2.userData.c.getPointAt(h2):t3.userData.c.getPointAt(h3);
    const beat=1+.12*sin(NOW*4),hs=C?1-ss(31.8,33,t):t>27?1-ss(27.4,28,t)*.55:t>18.4&&t<22.6?1-ss(18.4,18.9,t):1;for(const[s,z]of[[head,4.6],[headCore,1.4]]){s.position.copy(hp);s.scale.setScalar(max(.001,z*beat*hs));s.visible=hs>.02}
    city.userData.edge.material.uniforms.uGain.value=C?1.2*(1-.6*ss(39,40,t)):.55+1.1*ss(10.6,11.4,t)*(1-ss(12.6,14,t));
    // delivery
    proj.visible=C;const bp=proj.userData.bp.material.uniforms,lk=proj.userData.links.material.uniforms;bp.uReveal.value=ss(31.7,33.7,t)*1.25;bp.uGain.value=1.9*(1-.85*ss(36.6,38.4,t))*(1-ss(39,40,t));
    const e=clamp((t-33.8)/2.2);for(const g of proj.userData.team){const k=ss(g.userData.d,g.userData.d+.5,e);g.position.lerpVectors(g.userData.from,g.userData.to,k);g.position.y+=sin(k*PI)*2.4;g.visible=k>.001;g.scale.setScalar(1.25*min(1,k*4)+.001)}
    lk.uReveal.value=ss(35,36.2,t);lk.uGain.value=1.8*(1-ss(38,39,t));proj.userData.links.visible=t>35;
    // Texas and the contract sheets
    const pb=plaza.userData;pb.blocks.uA.value=ss(17.2,20,t);pb.blocks.uX.value=ss(22.7,23.9,t);pb.line.uH.value=ss(18.4,20.4,t);pb.line.uG.value=1-ss(22.6,23.1,t);
    const d=ss(20.3,21.1,t),f=ss(22.8,25.9,t),g=ss(25.7,26.7,t);sheets.forEach((s,i)=>{s.visible=t>20.35&&t<26.75&&(i===0||t>22.6);const sp=ss(22.6,23.3,t)*(i-1.5),op=ss(21,21.5,t)*(1-ss(22.45,22.8,t)),P=V(mix(TEX.x,mix(11.6,16.6,ss(20.8,21.5,t)),d),7.8,mix(-116.5,-113,d));
      const to=hall.userData.p[i];s.position.set(mix(P.x,to.x,f)+sp*1.7*(1-f),mix(P.y,3.05,f)+sin(f*PI)*2,mix(P.z,HALLZ+.4,f));s.rotation.set(-.05,mix(1.1,-.30,d)*(1-f)+sin(f*PI)*(i-1.5)*.22,0);s.scale.setScalar(mix(.05,1,d)*mix(1,.62,f)*(1-g*.98));s.material.opacity=(1-g*g)*(1-op)*(i?ss(22.65,22.9,t):1)});
    hall.userData.o.forEach((o,i)=>{const k=ss(25.9+i*.1,26.9+i*.1,t),H=ss(HT[i],HT[i]+.7,NOW),now=H*(1-.45*ss(HT[i]+1.9,HT[i]+2.7,NOW)*(i<3?1:0));o.scale.setScalar(max(.001,k*(.98+.08*now)));o.rotation.set(0,(i===3?.12:.42)*sin(NOW*.7+i*1.3)+(1-k)*3,0);o.position.y=3.05+sin(NOW*1.1+i)*.07;o.userData.m.uniforms.uHi.value=now;o.userData.l.color.setRGB(mix(.25,1.5,now),mix(.4,1.15,now),mix(.8,.75,now));hall.userData.forks[i].uH.value=ss(HT[i]-.7,HT[i]+.25,NOW);hall.userData.forks[i].uG.value=.9});
    U.uFog.value=C&&t<44?mix(.0032,.0062,ss(41.5,43.8,t)):.0062;
  }
  const T15=tan(15*PI/180);
  function monitor(t,target){                // before 6s: approach. After 44s: pull back, then the webcam
    field.visible=false;const tv=table.visible;table.visible=false;R.setRenderTarget(wrt);R.render(world,wcam);table.visible=tv;
    const wk=asp<1.2?1.25/asp:1,s=asp<1.2?0:1;let p,l;
    if(t<20){const end=14*PITCH/(2*T15),k=clamp((t-1.6)/4),q=k*k*(1.6-.6*k),o=1-ss(1.2,4,t);p=[(-5.5*s+sin(NOW*.5)*.5)*o,1.6*o,exp(mix(log(43*wk),log(end),q))];l=[-6.4*s*o,-.2*o,0]}
    else{const z0=hv()/(2*T15),c=ss(47.4,50,t);p=[.9*c,8.9*c,mix(exp(mix(log(z0),log(41*wk),ss(44.3,47.6,t))),5.6,c)];l=[0,8.68*ss(47.2,49.4,t),0]}
    const lv=ss(48.6,49.6,t);led.material.color.setRGB(2.4*lv,1.3*lv,.36*lv);cam.fov=30;cam.aspect=asp;cam.near=.05;cam.position.set(...p);cam.lookAt(...l);cam.updateProjectionMatrix();R.setRenderTarget(target);R.render(desk,cam)}
  function through(t,target){                // through the pixel layer; starts with 14 rows in view, matching the monitor shot
    const k=clamp((t-5.55)/1.25),q=.35*k*k*(3-2*k)+.65*k,D=14*PF/(2*tan(FP/2)*hv()/SH),p=WPOS.clone().addScaledVector(WDIR,-(FL+D)*(1-q));R.setRenderTarget(wrt);R.render(world,wcam);field.visible=true;
    setCam(p.toArray(),p.clone().addScaledVector(WDIR,50).toArray(),wf,.02);R.setRenderTarget(target);R.render(world,cam);field.visible=false}
  function shot(c,target){field.visible=false;setCam(c.p,c.l,c.f);R.setRenderTarget(target);R.render(world,cam)}
  const lab=HX.map(x=>V(x,0,HALLZ+2));
  function render(t){
    NOW=clamp(t,0,DUR);t=warp(NOW);let k=0,px=0;
    if(t<5.55){state(t);monitor(t,A)}
    else if(t<5.85){state(t);monitor(t,A);k=ss(5.55,5.85,t);through(t,Bt)}
    else if(t<6.8){state(t);through(t,A)}
    else if(t<29.4){state(t);shot(camB(t),A)}
    else if(t<30.2){state(29.69);shot(camB(t),A);state(max(t,29.71));shot(camC(t),Bt);k=ss(29.4,30.2,t)}
    else if(t<44.3){state(t);shot(camC(t),A);px=ss(43.1,44.2,t)}
    else{state(t);monitor(t,A)}
    const X=pMix.uniforms,D=pDown.uniforms,vh=hv();X.k.value=k;X.px.value=px;X.n.value.set(vh*asp/PITCH,vh/PITCH);draw(pMix,M);
    D.a.value=M.texture;D.th.value=.55;D.d.value.set(1/M.width,1/M.height);draw(pDown,b1);
    const bl=(x,y)=>{const B=pBlur.uniforms;for(let i=1;i<3;i++){B.a.value=x.texture;B.d.value.set(i/x.width,0);draw(pBlur,y);B.a.value=y.texture;B.d.value.set(0,i/x.height);draw(pBlur,x)}};bl(b1,b1b);
    D.a.value=b1.texture;D.th.value=0;D.d.value.set(1/b1.width,1/b1.height);draw(pDown,b2);bl(b2,b2b);
    pOut.uniforms.fl.value=.45*exp(-(((t-6.35)/.13)**2));pOut.uniforms.fd.value=ss(-.1,.9,t);draw(pOut,null);
    if(t<26||t>30)return null;const c=camB(t);setCam(c.p,c.l,c.f);cam.updateMatrixWorld();return lab.map(v=>{const q=v.clone().project(cam);return[(q.x+1)/2,(1-q.y)/2]})}
  return{render,size}}
