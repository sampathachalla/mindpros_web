// LCG09 The Communication Keyboard: scene source.
// One deterministic timeline. window.renderAt(t) draws the frame for any time t (seconds, 0..128).
// Nothing depends on the previous frame, so t can come from a clock, from scroll or from a click.
// Order of this file: helpers, shaders, keyboard, presses, light path, props by scene, camera,
// post effects, overlay text, renderAt.
import * as T from 'three';
import { RoundedBoxGeometry as RB } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { geoEquirectangular, geoPath, geoGraticule10 } from 'd3-geo';
import { feature, mesh as tmesh } from 'topojson-client';
import land110 from 'world-atlas/land-110m.json';
import c50 from 'world-atlas/countries-50m.json';
import us from 'us-atlas/states-10m.json';
const W = 1920,
  H = 1080,
  V = (x, y, z) => new T.Vector3(x, y, z),
  FONT = '"Inter Display", Inter, sans-serif';
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)),
  lerp = (a, b, k) => a + (b - a) * k;
const sm = (a, b, t) => {
  const x = cl((t - a) / (b - a));
  return x * x * (3 - 2 * x);
};
const eo = (x) => 1 - Math.pow(1 - cl(x), 3);
const spr = (x) => (x <= 0 ? 0 : 1 - Math.exp(-6.5 * x) * Math.cos(9 * x)); // mechanical settle
const pop = (t, a, b, d = 0.45) => spr((t - a) / (d * 1.6)) * (1 - sm(b - d, b, t));
const h1 = (n) => {
  const s = Math.sin(n * 127.1 + 11.7) * 43758.5453;
  return s - Math.floor(s);
};
const WARM = V(1, 0.52, 0.17),
  COOL = V(0.32, 0.55, 1);
// ---------- renderer
const R = new T.WebGLRenderer({
  antialias: false,
  preserveDrawingBuffer: true,
  powerPreference: 'high-performance',
});
R.setPixelRatio(1);
R.setSize(W, H);
R.autoClear = false;
R.outputColorSpace = T.LinearSRGBColorSpace;
R.toneMapping = T.NoToneMapping;
document.body.appendChild(R.domElement);
const S = new T.Scene(),
  cam = new T.PerspectiveCamera(32, W / H, 0.012, 70);
const G = {
  uSig: { value: V(0, 0, 0) },
  uSigI: { value: 0 },
  uAmb: { value: 1 },
  uF: { value: 5 },
  uAp: { value: 1 },
  uT: { value: 0 },
  uL: { value: [0].map(() => new T.Vector4(0, -99, 0, 0)) },
  uLC: { value: [0].map(() => V(1, 1, 1)) },
  uUnder: { value: 0 },
};
const LIB = `
precision highp float;
uniform vec3 uSig;uniform float uSigI,uAmb,uF,uAp,uT;uniform vec4 uL[1];uniform vec3 uLC[1];
const vec3 WARM=vec3(1.,.52,.17);
float bx(float x,float a,float b,float s){return smoothstep(a-s,a+s,x)*(1.-smoothstep(b-s,b+s,x));}
vec3 env(vec3 r,float ro){float s=.05+ro*.55;float az=atan(r.x,-r.z);
 vec3 c=mix(vec3(.006,.008,.012),vec3(.035,.045,.065),smoothstep(-.3,1.,r.y));
 float k=1.-ro*.6;
 c+=vec3(.62,.78,1.05)*1.5*k*bx(az,-1.1,.8,s*1.5)*bx(r.y,.3,.62,s);
 c+=vec3(1.,.9,.8)*.55*k*bx(az,1.5,2.3,s)*bx(r.y,.1,.8,s);
 c+=vec3(.4,.55,1.)*.35*k*bx(az,-2.7,-1.9,s)*bx(r.y,.0,.7,s);return c;}
float coc(vec3 p){float d=distance(p,cameraPosition);return clamp((abs(d-uF)/d-.045)*uAp,0.,1.);}
vec3 shade(vec3 p,vec3 n,vec3 al,float ro,float ao){vec3 v=normalize(cameraPosition-p);
      float nv=max(dot(n,v),0.);
 vec3 r=reflect(-v,n);float F=.04+.96*pow(1.-nv,5.)*(1.-ro*.75);
 vec3 l=normalize(vec3(-.35,.8,-.5));
 vec3 c=al*(vec3(.05,.062,.085)*(.6+.4*n.y)+vec3(.55,.68,.9)*max(dot(n,l),0.)*.42);
 c+=env(r,ro)*F*(1.2);c*=uAmb*ao;
 vec3 d=uSig-p;float q=dot(d,d);d/=sqrt(q);float a=uSigI/(q*3.+.06);
 float nl=max(dot(n,d),0.);vec3 hh=normalize(d+v);float sp=pow(max(dot(n,hh),0.),mix(90.,12.,ro))
      *(1.-ro*.7);
 c+=WARM*a*(al*nl*.55+sp*nl*.35);
 for(int i=0;i<1;i++){d=uL[i].xyz-p;q=dot(d,d);d/=sqrt(q);a=uL[i].w/(q*3.+.06);nl=max(dot(n,d),0.);
      c+=uLC[i]*a*al*nl*.55;}
 return c;}
vec3 fog(vec3 c,vec3 p){float d=distance(p,cameraPosition);
      return mix(vec3(.0035,.005,.008),c,exp(-d*d*.0009));}
`;
const VS = `varying vec3 vP,vN,vO,vM;varying vec2 vU;void main(){vM=normal;
      vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vO=position;vU=uv;
      vN=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}`;
const white = new T.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1);
white.needsUpdate = true;
function mat(o = {}) {
  const u = {
    ...G,
    uC: { value: o.c || V(0.1, 0.11, 0.13) },
    uRo: { value: o.ro ?? 0.5 },
    uE: { value: o.e || V(0, 0, 0) },
    uM: { value: o.map || white },
    uW: { value: o.win || 0 },
    uSd: { value: o.seed || 0 },
    uEM: { value: o.em || 0 },
    uLo: { value: o.loc || 0 },
  };
  return new T.ShaderMaterial({
    uniforms: u,
    vertexShader: VS,
    side: o.side ?? T.FrontSide,
    fragmentShader:
      LIB +
      `
 uniform vec3 uC,uE;uniform float uRo,uW,uSd,uEM,uLo;uniform sampler2D uM;varying vec3 vP,vN,vO,vM;
      varying vec2 vU;
 float hh(vec2 p){return fract(sin(dot(p,vec2(12.99,78.23))+uSd)*43758.5);}
 void main(){vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;vec4 m=texture2D(uM,vU);m.rgb*=m.rgb;
 vec3 c=shade(vP,n,uC*m.rgb,uRo,1.)+uE+m.rgb*uEM;
 vec3 q=uLo>.5?vO:vP;if(uW>0.&&abs(vM.y)<.5){vec2 g=vec2(abs(vM.x)>.5?q.z:q.x,q.y)*uW+.5*uLo;
      vec2 f=fract(g),i=floor(g);
  float w=bx(f.x,.22,.78,.06)*bx(f.y,.25,.75,.06);float on=step(.42,hh(i+floor(vM.xz*3.+.5)));
  c+=mix(WARM,vec3(.55,.75,1.),step(.8,hh(i+7.)))*w*on*.9*(.5+hh(i+3.));}
 gl_FragColor=vec4(fog(c,vP),coc(vP));}`,
  });
}
const ADD = {
  transparent: true,
  depthWrite: false,
  blending: T.CustomBlending,
  blendEquation: T.AddEquation,
  blendSrc: T.OneFactor,
  blendDst: T.OneFactor,
  blendEquationAlpha: T.MinEquation,
  blendSrcAlpha: T.OneFactor,
  blendDstAlpha: T.OneFactor,
};
function glass(o = {}) {
  return new T.ShaderMaterial({
    ...ADD,
    side: T.DoubleSide,
    uniforms: {
      ...G,
      uG: { value: o.g || 0 },
      uK: { value: o.k ?? 1 },
      uC: { value: o.c || WARM },
    },
    vertexShader: VS,
    fragmentShader:
      LIB +
      `
 uniform float uG,uK;uniform vec3 uC;varying vec3 vP,vN,vO;void main(){vec3 n=normalize(vN);
      vec3 v=normalize(cameraPosition-vP);if(dot(n,v)<0.)n=-n;
 float nv=dot(n,v),F=.05+.95*pow(1.-nv,3.);vec3 c=env(reflect(-v,n),.45)*F*.8*max(uAmb,.15)
      +vec3(.35,.55,.9)*F*.05;
 vec3 rr=refract(-v,n,.7);c+=env(rr,.3)*.02;c+=uC*uG*(.012+F*.22);
 vec3 d=uSig-vP;float q=dot(d,d);c+=WARM*uSigI/(q*3.+.06)*F*.25;
 float near=smoothstep(.02,.25,distance(vP,cameraPosition));c*=uK*near;
      gl_FragColor=vec4(c,mix(1.,coc(vP),clamp(F*2.,0.,1.)));}`,
  });
}
function sprMat(tex, c = WARM, mode = 0) {
  return new T.ShaderMaterial({
    ...ADD,
    side: T.DoubleSide,
    uniforms: {
      ...G,
      uM: { value: tex || white },
      uC: { value: c },
      uA: { value: 1 },
      uMd: { value: mode },
    },
    vertexShader: VS,
    fragmentShader:
      LIB +
      `
 uniform sampler2D uM;uniform vec3 uC;uniform float uA,uMd;varying vec3 vP,vN,vO;varying vec2 vU;
      void main(){float a;
 if(uMd>.5){float r=length(vU-.5)*2.;a=exp(-r*r*5.)*.35+exp(-r*r*70.)*1.6;a*=smoothstep(1.,.7,r);
      }else a=texture2D(uM,vU).a;
 a*=uA;gl_FragColor=vec4(uC*a,mix(1.,uMd>.5?coc(vP):0.,clamp(a*1.5,0.,1.)));}`,
  });
}
// ---------- polylines
function lines(polys, w, c = WARM) {
  const P = [],
    A = [],
    B = [],
    E = [],
    ix = [];
  let n = 0;
  polys.forEach((pl, id) => {
    let L = 0;
    const cum = [0];
    for (let i = 1; i < pl.length; i++) {
      L += pl[i].distanceTo(pl[i - 1]);
      cum.push(L);
    }
    for (let i = 1; i < pl.length; i++) {
      const a = pl[i - 1],
        b = pl[i];
      for (const [e, s] of [
        [0, -1],
        [0, 1],
        [1, -1],
        [1, 1],
      ]) {
        const p = e ? b : a;
        P.push(p.x, p.y, p.z);
        A.push(a.x, a.y, a.z);
        B.push(b.x, b.y, b.z);
        E.push(s, cum[i - 1 + e] / L, id);
      }
      ix.push(n, n + 1, n + 2, n + 2, n + 1, n + 3);
      n += 4;
    }
  });
  const g = new T.BufferGeometry();
  const f = (k, v) => g.setAttribute(k, new T.Float32BufferAttribute(v, 3));
  f('position', P);
  f('aA', A);
  f('aB', B);
  f('aE', E);
  g.setIndex(ix);
  const m = new T.ShaderMaterial({
    ...ADD,
    side: T.DoubleSide,
    uniforms: {
      ...G,
      uC: { value: c },
      uA: { value: 1 },
      uP: { value: 1 },
      uW: { value: w },
      uSt: { value: 0 },
      uBase: { value: 0.35 },
      uSp: { value: 0.6 },
    },
    vertexShader: `attribute vec3 aA,aB,aE;uniform float uW;varying vec3 vP;varying vec3 vE;
      void main(){vec4 a=modelViewMatrix*vec4(aA,1.),b=modelViewMatrix*vec4(aB,1.)
      ,p=modelViewMatrix*vec4(position,1.);
 vec3 d=normalize(b.xyz-a.xyz);vec3 s=normalize(cross(d,normalize(p.xyz)));p.xyz+=s*aE.x*uW;
      vP=(modelMatrix*vec4(position,1.)).xyz;vE=aE;gl_Position=projectionMatrix*p;}`,
    fragmentShader:
      LIB +
      `uniform vec3 uC;uniform float uA,uP,uSt,uBase,uSp;varying vec3 vP,vE;void main(){float id=vE.z;
      float pr=clamp(uP*(1.+uSt)-uSt*fract(id*.618),0.,1.);
 float on=step(vE.y,pr)*step(.0001,pr);float e=exp(-vE.x*vE.x*5.);
      float hd=exp(-abs(vE.y-pr)*14.)*step(pr,.995)*2.;
 float ph=fract(uT*uSp+id*.37);float pu=exp(-pow((vE.y-ph)*11.,2.))*1.6;
 float a=on*e*(uBase+hd+pu)*uA;gl_FragColor=vec4(uC*a,mix(1.,coc(vP),clamp(a*2.,0.,1.)));}`,
  });
  const o = new T.Mesh(g, m);
  o.frustumCulled = false;
  o.renderOrder = 7;
  o.set = (p, a = 1) => {
    m.uniforms.uP.value = p;
    m.uniforms.uA.value = a;
    o.visible = p > 0 && a > 0.004;
  };
  return o;
}
const curve = (pts, n = 40) => new T.CatmullRomCurve3(pts).getPoints(n);
const arc = (a, b, h, n = 24) =>
  new T.QuadraticBezierCurve3(
    a,
    a
      .clone()
      .add(b)
      .multiplyScalar(0.5)
      .add(V(0, h, 0)),
    b,
  ).getPoints(n);
// ---------- canvas textures
function cv(w, h, f) {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  const x = c.getContext('2d');
  f(x, w, h);
  const t = new T.CanvasTexture(c);
  t.colorSpace = T.NoColorSpace;
  t.anisotropy = 8;
  t.generateMipmaps = true;
  t.minFilter = T.LinearMipmapLinearFilter;
  t.ctx = x;
  return t;
}
const glyphT = {};
const glyph = (ch) =>
  (glyphT[ch] ??= cv(128, 128, (x) => {
    x.fillStyle = '#fff';
    x.font = `600 96px ${FONT}`;
    x.textAlign = 'center';
    x.textBaseline = 'middle';
    x.fillText(ch, 64, 68);
  }));
const docT = cv(512, 680, (x, w, h) => {
  x.fillStyle = '#dfe6f0';
  x.fillRect(0, 0, w, h);
  x.fillStyle = '#33425c';
  x.fillRect(48, 52, 230, 26);
  x.fillStyle = '#8d9ab0';
  for (let i = 0; i < 13; i++) x.fillRect(48, 120 + i * 40, i % 4 == 3 ? 230 : 416, 11);
});
// ---------- keyboard
const LEG = [];
const AT = 16,
  atlas = document.createElement('canvas');
atlas.width = atlas.height = 2048;
const ax = atlas.getContext('2d');
function leg(s) {
  let i = LEG.indexOf(s);
  if (i < 0) {
    i = LEG.length;
    LEG.push(s);
    const x = (i % AT) * 128 + 64,
      y = ((i / AT) | 0) * 128 + 66;
    ax.fillStyle = '#fff';
    ax.textAlign = 'center';
    ax.textBaseline = 'middle';
    ax.font = `500 ${s.length == 1 ? 72 : s.length < 4 ? 46 : 34}px ${FONT}`;
    if ('↑↓←→'.includes(s)) {
      ax.save();
      ax.translate(x, y);
      ax.rotate({ '↑': 0, '→': 1.5708, '↓': 3.1416, '←': -1.5708 }[s]);
      ax.strokeStyle = '#fff';
      ax.lineWidth = 8;
      ax.lineCap = ax.lineJoin = 'round';
      ax.beginPath();
      ax.moveTo(0, 28);
      ax.lineTo(0, -28);
      ax.moveTo(-20, -8);
      ax.lineTo(0, -28);
      ax.lineTo(20, -8);
      ax.stroke();
      ax.restore();
    } else ax.fillText(s, x, y);
  }
  return i;
}
function capGeo(w, d, h, top = 0.13, dish = 0.035) {
  const N = 7,
    rings = [],
    P = [],
    U = [],
    ix = [];
  const ring = (hw, hd, r, y) => {
    const o = [];
    for (let q = 0; q < 4; q++)
      for (let i = 0; i <= N; i++) {
        const a = ((q + i / N) * Math.PI) / 2;
        const cx = (q == 0 || q == 3 ? 1 : -1) * (hw - r),
          cz = (q < 2 ? 1 : -1) * (hd - r);
        o.push([cx + Math.cos(a) * r, y, cz + Math.sin(a) * r]);
      }
    return o;
  };
  const hw = w / 2 - 0.035,
    hd = d / 2 - 0.035;
  rings.push(ring(hw, hd, 0.07, 0));
  for (const k of [0.45, 0.9]) {
    rings.push(ring(hw - top * k, hd - top * k, 0.07 + 0.07 * k, h * k));
  }
  for (const [i, y] of [
    [0.012, 0.955],
    [0.035, 0.985],
    [0.07, 1],
  ])
    rings.push(ring(hw - top - i + 0.01, hd - top - i + 0.01, 0.14, h * y));
  const tw = hw - top - 0.06,
    td = hd - top - 0.06;
  for (const k of [0.75, 0.4, 0.0004])
    rings.push(ring(tw * k, td * k, 0.14 * k, h - dish * (1 - k * k)));
  rings.forEach((r) =>
    r.forEach((p) => {
      P.push(...p);
      U.push(p[0], p[2]);
    }),
  );
  const M = rings[0].length;
  for (let j = 0; j < rings.length - 1; j++)
    for (let i = 0; i < M; i++) {
      const a = j * M + i,
        b = j * M + ((i + 1) % M),
        c = a + M,
        e = b + M;
      ix.push(a, c, b, b, c, e);
    }
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
  g.setAttribute('uv', new T.Float32BufferAttribute(U, 2));
  g.setIndex(ix);
  g.computeVertexNormals();
  return g;
}
const rows = [
  [
    -3.3,
    [
      ['Esc', 1],
      0,
      ['F1', 1],
      ['F2', 1],
      ['F3', 1],
      ['F4', 1],
      ['*0', 1.25],
      ['*1', 1.25],
      ['*2', 1.25],
      ['*3', 1.25],
      ['F9', 1],
      ['F10', 1],
      ['F11', 1],
      ['F12', 1],
      ['Del', 1],
    ],
  ],
  [
    -2,
    [...'`1234567890-=']
      .map((c) => [c, 1])
      .concat([
        ['Back', 2],
        ['Home', 1],
      ]),
  ],
  [-1, [['Tab', 1.5], ...[...'QWERTYUIOP[]'].map((c) => [c, 1]), ['\\', 1.5], ['PgUp', 1]]],
  [0, [['Caps', 1.75], ...[..."ASDFGHJKL;'"].map((c) => [c, 1]), ['Enter', 2.25], ['PgDn', 1]]],
  [
    1,
    [
      ['Shift', 2.25],
      ...[...'ZXCVBNM,./'].map((c) => [c, 1]),
      ['Shift ', 1.75],
      ['↑', 1],
      ['End', 1],
    ],
  ],
  [
    2,
    [
      ['Ctrl', 1.25],
      ['@', 1.25],
      ['Alt', 1.25],
      ['', 6.25],
      ['Alt ', 1],
      ['Fn', 1],
      ['Ctrl ', 1],
      ['←', 1],
      ['↓', 1],
      ['→', 1],
    ],
  ],
];
const K = {},
  keys = [],
  Y0 = 0.26,
  CH = 0.44,
  geos = {};
const atT = new T.CanvasTexture(atlas);
atT.colorSpace = T.NoColorSpace;
atT.anisotropy = 8;
rows.forEach(([z, r], ri) => {
  let x = -8;
  r.forEach((k) => {
    if (k === 0) {
      x += 1;
      return;
    }
    if (k < 0) {
      x -= k;
      return;
    }
    const [n, w] = k,
      cx = x + w / 2;
    x += w;
    const id = n.trim() || 'Space';
    const sp = n[0] == '*' || n == '@';
    const g = (geos[w + (sp ? n[0] : '')] ??= capGeo(
      w,
      1,
      n == '@' ? 0.24 : CH,
      n == '@' ? 0.07 : 0.13,
      sp ? 0.004 : 0.035,
    ));
    let m;
    {
      const li = leg(sp ? ' ' : n.trim() || ' ');
      m = new T.ShaderMaterial({
        uniforms: {
          ...G,
          uAt: { value: atT },
          uI: { value: new T.Vector2(li % AT, (li / AT) | 0) },
          uLit: { value: 0 },
          uY: { value: Y0 },
          uAc: { value: id == 'Enter' || n[0] == '*' ? 1 : 0 },
        },
        vertexShader: VS,
        fragmentShader:
          LIB +
          `
  uniform sampler2D uAt;uniform vec2 uI;uniform float uLit,uY,uAc;varying vec3 vP,vN,vO;
      varying vec2 vU;void main(){if(cameraPosition.y<.8&&cameraPosition.z>0.&&distance(cameraPosition,
      vP)<.62)discard;vec3 n=normalize(vN);
  float ao=mix(.18,1.,smoothstep(.1,.42,vO.y));vec3 c=shade(vP,n,vec3(.085,.094,.115),.42,ao);
  vec2 q=vU/.62+.5;float m=0.;if(vO.y>.36&&q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.)m=texture2D(uAt,
      vec2((uI.x+q.x)/16.,1.-(uI.y+q.y)/16.)).a;
  c=mix(c,vec3(.3,.34,.4)*uAmb*.55,m*.8);c+=WARM*m*uLit*1.5;c+=WARM*uLit*exp(-vO.y*9.)*.75*(1.-abs(n.y)
      );
  c+=WARM*uAc*uLit*bx(vO.y,.36,.43,.01)*.6*(1.-smoothstep(.55,.85,n.y));
  gl_FragColor=vec4(fog(c,vP),coc(vP));}`,
      });
    }
    const o = new T.Mesh(g, m);
    o.position.set(cx, Y0, z);
    if (n[0] == '*') o.rotation.x = 0.13;
    S.add(o);
    const e = { id, o, m, x: cx, z, w, sp, ps: [], pass: [] };
    keys.push(e);
    K[id] = e;
  });
});
{
  const plate = mat({ c: V(0.055, 0.06, 0.075), ro: 0.35, side: T.DoubleSide });
  plate.fragmentShader = plate.fragmentShader.replace(
    'void main(){',
    'void main(){if(distance(cameraPosition.xz,vP.xz)<.55&&cameraPosition.y<.75)discard;',
  );
  const p = new T.Mesh(new T.PlaneGeometry(16.6, 6.9), plate);
  p.rotation.x = -Math.PI / 2;
  p.position.set(0, 0, -0.65);
  p.renderOrder = 2;
  S.add(p);
  const fr = mat({ c: V(0.07, 0.078, 0.095), ro: 0.28 });
  const bar = (w, h, d, x, y, z) => {
    const b = new T.Mesh(new RB(w, h, d, 4, 0.09), fr);
    b.position.set(x, y, z);
    S.add(b);
  };
  bar(17, 1.05, 0.4, 0, -0.08, 2.8);
  bar(17, 1.05, 0.4, 0, -0.08, -4.1);
  bar(0.4, 1.05, 7.3, -8.35, -0.08, -0.65);
  bar(0.4, 1.05, 7.3, 8.35, -0.08, -0.65);
  const pcb = new T.ShaderMaterial({
    uniforms: G,
    vertexShader: VS,
    fragmentShader:
      LIB +
      `varying vec3 vP,vN,vO;varying vec2 vU;float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))
      *45758.5);}
 void main(){vec3 n=vec3(0.,1.,0.);vec2 g=vP.xz*7.;float a=h(vec2(floor(g.y),floor(g.x/9.))),
      b=h(vec2(floor(g.x),floor(g.y/8.))+5.);
 float l=max(bx(fract(g.y),.42,.58,.03)*step(.35,a),bx(fract(g.x),.42,.58,.03)*step(.55,b));
 vec3 c=shade(vP,n,mix(vec3(.02,.05,.06),vec3(.35,.25,.14),l),.3,1.);float d=distance(vP.xz,uSig.xz);
 float run=pow(.5+.5*sin(uT*7.-(h(vec2(floor(g.y),floor(g.x/9.)))*20.+g.x*.6)),14.);
 c+=WARM*l*(exp(-d*1.1)*.9+run*.35*exp(-d*.45));gl_FragColor=vec4(fog(c,vP),coc(vP));}`,
  });
  const q = new T.Mesh(new T.PlaneGeometry(16.6, 6.9), pcb);
  q.rotation.x = -Math.PI / 2;
  q.position.set(0, -0.52, -0.65);
  q.renderOrder = 3;
  S.add(q);
  const pin = new T.InstancedMesh(
      new T.CylinderGeometry(0.03, 0.03, 0.52, 10, 1, true),
      mat({ c: V(0.5, 0.4, 0.28), ro: 0.25 }),
      keys.length * 3,
    ),
    sw = new T.InstancedMesh(
      new T.BoxGeometry(0.62, 0.3, 0.62),
      mat({ c: V(0.03, 0.033, 0.04), ro: 0.5 }),
      keys.length,
    ),
    st = new T.InstancedMesh(
      new T.BoxGeometry(0.16, 0.3, 0.16),
      mat({ c: V(0.5, 0.2, 0.06), ro: 0.4 }),
      keys.length,
    );
  const M = new T.Matrix4();
  pin.vertexShader = sw.vertexShader;
  for (const a of [pin, sw, st]) {
    a.material.vertexShader = VS.replace('modelMatrix*vec4', 'modelMatrix*instanceMatrix*vec4');
    a.material.fragmentShader = a.material.fragmentShader.replace(
      'void main(){',
      'void main(){if(distance(cameraPosition,vP)<.75&&cameraPosition.y<.75)discard;',
    );
  }
  keys.forEach((k, i) => {
    [
      [-0.2, 0.1],
      [0.2, 0.1],
      [0, -0.2],
    ].forEach(([a, b], j) =>
      pin.setMatrixAt(i * 3 + j, M.makeTranslation(k.x + a, -0.26, k.z + b)),
    );
    sw.setMatrixAt(i, M.makeTranslation(k.x, 0.13, k.z));
    st.setMatrixAt(i, M.makeTranslation(k.x, 0.36, k.z));
  });
  for (const a of [pin, sw, st]) {
    a.frustumCulled = false;
    a.renderOrder = 1;
    S.add(a);
  }
  const desk = new T.Mesh(new T.PlaneGeometry(90, 60), mat({ c: V(0.03, 0.034, 0.042), ro: 0.6 }));
  desk.rotation.x = -Math.PI / 2;
  desk.position.y = -0.62;
  desk.renderOrder = 4;
  S.add(desk);
}
// ---------- timeline of presses
const press = (id, t) => K[id].ps.push(t);
press('M', 1.5);
press('@', 32.5);
const pr = (id, t) => {
  let p = 0;
  for (const a of K[id].ps) {
    const x = t - a;
    if (x > -0.06 && x < 0.45) p = Math.max(p, x < 0 ? sm(-0.06, 0, x) : 1 - sm(0.1, 0.36, x));
  }
  return p;
};
const FX = [0, 1, 2, 3].map((i) => K['*' + i].x);
[
  ['W', 10.5],
  ['E', 10.95],
  ['N', 11.7],
  ['E', 12.0],
  ['E', 12.25],
  ['D', 12.5],
  ['H', 13.3],
  ['E', 13.5],
  ['L', 13.68],
  ['P', 13.86],
].forEach((a) => press(...a));
[0, 1, 2, 3].forEach((i) => press('*' + i, 52.3 + i * 4));
['↑', '←', '→', '↓'].forEach((k, i) => {
  press(k, 74.2 + i * 4);
  press(k, 90.45);
});
press('Enter', 113.95);
const msgKeys = 'WENEEDASMALLTEAMTOMODERNIZEOURINTAKESYSTEM';
// ---------- signal path
const path = [
  [0, 0.75, 0.1, 1.42],
  [1.5, 0.75, 0.1, 1.42],
  [2.6, 0.7, 0.12, 1.46],
  [3.6, -2, 0.12, 0.5],
  [4.6, -6.1, 0.12, 1.5],
  [5.5, -4.5, 0.12, -2.6],
  [6.4, 0.5, 0.12, -2.65],
  [7.3, 5, 0.12, -1.5],
  [8.1, 6.5, 0.12, 1.5],
  [8.9, 3.4, 0.12, 0.5],
  [10, -1, 0.12, 0.5],
  [12, -0.5, 0.3, 0.5],
  [13.6, -0.5, 2.05, -0.6],
  [16.2, -0.5, 2.2, -0.6],
  [17.8, -0.25, 1.35, 0],
  [19, -0.25, 1.5, 0],
  [22, -0.3, 1.55, 0],
  [25, -0.3, 1.3, -0.3],
  [26.5, 0.2, 3.2, -0.8],
  [28, -0.5, 2.8, -0.4],
  [29.6, -5.4, 1.6, 1.7],
  [31.2, -6.125, 1.75, 2.0],
  [32.5, -6.125, 1.16, 2.0],
  [33.6, -5.35, 1.3, 2.0],
  [36, -5.45, 1.35, 1.8],
];
const lat = (la, lo, r) =>
  V(
    Math.cos(la * 0.01745) * Math.sin(lo * 0.01745) * r,
    Math.sin(la * 0.01745) * r,
    Math.cos(la * 0.01745) * Math.cos(lo * 0.01745) * r,
  );
const GC = V(-6.125, 0.68, 2),
  GR = 0.44,
  GS = GR / 0.3,
  LO = -81;
const onG = (la, lo, r = GR) => lat(la, lo - LO, r).add(GC);
const OFF = [
  ['Baltimore HQ', 39.29, -76.61, 0.034, 39.4],
  ['Baton Rouge', 30.45, -91.19, 0.02, 40.8],
  ['Columbia, SC', 34, -81.03, 0.022, 42.1],
  ['Toronto', 43.65, -79.38, 0.024, 43.4],
  ['Quebec City', 46.81, -71.21, 0.022, 44.7],
];
OFF.forEach((o) => {
  const p = onG(o[1], o[2], GR + (o[3] * 1.55 + 0.012) * GS);
  path.push([o[4] - 0.15, p.x, p.y, p.z], [o[4] + 0.45, p.x, p.y, p.z]);
});
path.push(
  [46.8, -6.125, 1.16, 2.12],
  [48.2, -6.1, 0.8, 2.55],
  [49.2, -6.0, -0.2, 1.9],
  [50.6, -0.6, -0.25, -1.9],
  [51.5, FX[0], 0.1, -2.66],
  [55.7, FX[0], 0.1, -2.66],
  [56.4, FX[1], 0.1, -2.66],
  [59.7, FX[1], 0.1, -2.66],
  [60.4, FX[2], 0.1, -2.66],
  [63.7, FX[2], 0.1, -2.66],
  [64.4, FX[3], 0.1, -2.66],
  [68.6, FX[3], 0.1, -2.66],
  [69.8, FX[3], 0.12, -2.66],
  [70.6, 3.2, 0.12, -1.5],
  [71.6, 5.6, 0.12, 0.5],
  [72.6, 6.5, 1.05, 1.5],
  [73.8, 6.5, 1.05, 1.5],
  [74.4, 6.5, 0.95, 1.2],
  [77.6, 6.75, 1.35, 0.75],
  [78.4, 5.5, 0.95, 2.2],
  [81.6, 5.5, 1.0, 2.2],
  [82.4, 7.5, 0.95, 2.2],
  [85.6, 7.5, 1, 2.2],
  [86.4, 6.5, 1.1, 2.2],
  [89.6, 6.5, 1.1, 2.2],
  [90.4, 6.5, 1.0, 1.6],
  [91.2, 6.5, 1.4, 1.4],
  [93, 6.5, 1.4, 1.4],
  [94, 6, 0.12, 0.55],
  [97, 5.875, 0.3, 0.2],
  [101, 5.875, 1.0, 0.3],
  [104, 5.875, 1.05, 0.3],
  [113, 5.875, 1.05, 0.3],
  [113.9, 5.875, 0.95, 0.1],
  [115, 5.875, 1.3, 0],
  [118.5, 5.875, 1.3, 0],
);
const RECALL = [
  [119.2, -0.5, 0.9, 0],
  [120.2, -6.125, 1.1, 2],
  [121.2, 0.5, 1.0, -3.3],
  [122.2, 6.5, 1.0, 1.5],
  [123.2, 5.875, 1.0, 0],
];
RECALL.forEach((p) => path.push(p));
path.push([128, 5.875, 1.0, 0]);
function pch(ks, j, t) {
  const n = ks.length;
  if (t <= ks[0][0]) return ks[0][j];
  if (t >= ks[n - 1][0]) return ks[n - 1][j];
  let i = 0;
  while (ks[i + 1][0] < t) i++;
  const h = (q) => ks[q + 1][0] - ks[q][0],
    d = (q) => (ks[q + 1][j] - ks[q][j]) / h(q);
  const sl = (q) => {
    if (q <= 0 || q >= n - 1) return 0;
    const a = d(q - 1),
      b = d(q);
    if (a * b <= 0) return 0;
    const w1 = 2 * h(q) + h(q - 1),
      w2 = h(q) + 2 * h(q - 1);
    return (w1 + w2) / (w1 / a + w2 / b);
  };
  const H_ = h(i),
    s = (t - ks[i][0]) / H_,
    s2 = s * s,
    s3 = s2 * s;
  return (
    ks[i][j] * (2 * s3 - 3 * s2 + 1) +
    sl(i) * H_ * (s3 - 2 * s2 + s) +
    ks[i + 1][j] * (3 * s2 - 2 * s3) +
    sl(i + 1) * H_ * (s3 - s2)
  );
}
const sigAt = (t) => V(pch(path, 1, t), pch(path, 2, t), pch(path, 3, t));
for (let t = 1.5; t < 100; t += 1 / 30) {
  if (t > 31 && t < 49) continue;
  const p = sigAt(t);
  if (p.y > 1.25) continue;
  keys.forEach((k) => {
    if (k.id == 'Enter') return;
    const d = Math.hypot(Math.max(0, Math.abs(p.x - k.x) - k.w / 2 + 0.4), p.z - k.z);
    if (d < 0.75 && !(k.pass.at(-1) > t - 1.5)) k.pass.push(t);
  });
}
// ---------- props
const ups = [],
  on = (f) => ups.push(f);
const add = (o, p) => {
  (p || S).add(o);
  return o;
};
const put = (g, m, x = 0, y = 0, z = 0, p) => {
  const o = new T.Mesh(g, m);
  o.position.set(x, y, z);
  p && p.add(o);
  return o;
};
const sc = (o, s) => {
  o.visible = s > 0.002;
  o.scale.setScalar(Math.max(s, 0.002));
};
const glowS = [];
function glow(c = WARM) {
  const o = new T.Mesh(new T.PlaneGeometry(1, 1), sprMat(null, c, 1));
  o.renderOrder = 9;
  glowS.push(o);
  S.add(o);
  o.set = (p, s, a) => {
    o.visible = a > 0.004;
    o.position.copy(p);
    o.scale.setScalar(s);
    o.material.uniforms.uA.value = a;
  };
  return o;
}
const lathe = new T.LatheGeometry(
    [
      [0, 0],
      [0.095, 0],
      [0.105, 0.015],
      [0.09, 0.05],
      [0.075, 0.16],
      [0.085, 0.27],
      [0.125, 0.37],
      [0.122, 0.4],
      [0.09, 0.425],
      [0.035, 0.44],
      [0.03, 0.47],
    ].map((a) => new T.Vector2(...a)),
    28,
  ),
  headG = new T.SphereGeometry(0.068, 24, 18);
function man(c = V(0.5, 0.33, 0.21), e = V(0.05, 0.02, 0.005)) {
  const g = new T.Group(),
    m = mat({ c, ro: 0.4, e });
  const b = put(lathe, m, 0, 0, 0, g);
  b.scale.z = 0.72;
  put(headG, m, 0, 0.525, 0, g);
  g.m = m;
  return g;
}
const metal = () => mat({ c: V(0.42, 0.46, 0.54), ro: 0.3 }),
  steel = metal(),
  warmM = mat({ c: V(0.7, 0.4, 0.18), ro: 0.35, e: V(0.16, 0.07, 0.02) }),
  dark = mat({ c: V(0.06, 0.07, 0.09), ro: 0.35 }),
  lite = mat({ c: V(0.62, 0.66, 0.74), ro: 0.45 });
const sigG = glow(),
  tail = [...Array(14)].map(() => glow());
// ===== SCENE 01 (P09-C01): letters and words =====
const quad = new T.PlaneGeometry(1, 1);
const CL = [];
function letter(ch) {
  const o = new T.Mesh(quad, sprMat(glyph(ch), V(1.25, 0.72, 0.32)));
  o.renderOrder = 8;
  S.add(o);
  CL.push(o);
  o.set = (p, s, a) => {
    o.visible = a > 0.004;
    o.position.copy(p);
    o.scale.setScalar(s);
    o.material.uniforms.uA.value = a;
  };
  return o;
}
const typed = 'WENEEDHELP',
  tt = [10.5, 10.95, 11.7, 12, 12.25, 12.5, 13.3, 13.5, 13.68, 13.86];
const cloud = [...'WENEEDHELPSTARTWITHTHENEED'].map((c, i) => ({
  o: letter(c),
  i,
  src: K[c],
  t: i < 10 ? tt[i] + 0.05 : 12.6 + (i - 10) * 0.09,
}));
const orbit = (i, t, k) => {
  const a = i * 2.4 + t * (0.35 + 0.9 * k),
    r = lerp(1.0 + h1(i) * 1.3, 0.75 + 0.35 * (i % 3), k);
  return V(
    -0.5 + Math.cos(a) * r,
    2.05 + lerp((h1(i + 9) - 0.5) * 1.5, ((i % 3) - 1) * 0.24, k) + Math.sin(t * 0.9 + i) * 0.05,
    -0.6 + Math.sin(a) * r,
  );
};
on((t) =>
  cloud.forEach((c) => {
    const x = t - c.t;
    if (x < 0 || t > 17.2) {
      c.o.visible = false;
      return;
    }
    const p = V(c.src.x, 0.8, c.src.z)
      .lerp(orbit(c.i, t, sm(14.2, 16, t)), eo(x / 1.8))
      .add(V(0, Math.sin(cl(x / 1.8) * 3.14) * 0.2, 0));
    p.lerp(V(-0.5, 2.05, -0.6), sm(16.1, 16.8, t));
    c.o.set(p, 0.2 + 0.08 * h1(c.i), sm(0, 0.15, x) * (1 - sm(16.2, 16.9, t)) * 0.9);
  }),
);
const words = [
  ['SPECIALIST', 16.0, 18.0, V(-0.25, 1.35, 0)],
  ['DELIVERY TEAM', 19.1, 21.9, V(-0.25, 1.4, 0)],
  ['AI USE CASE', 22.2, 24.9, V(-0.3, 1.2, -0.2)],
  ['INFRASTRUCTURE', 25.4, 28.2, V(-6.1, 1.4, 2)],
];
const right = V(),
  upv = V(),
  fwd = V();
const widths = (() => {
  const x = document.createElement('canvas').getContext('2d');
  x.font = `600 96px ${FONT}`;
  return (c) => x.measureText(c).width / 128;
})();
words.forEach(([w, a, b, end], wi) => {
  const ls = [...w].map(letter);
  let x = 0;
  const xs = [...w].map((c) => {
    const q = widths(c) + 0.09;
    x += q;
    return x - q / 2;
  });
  const tot = x;
  on((t) => {
    const vis = t > a && t < b + 1.8;
    ls.forEach((o, i) => {
      if (!vis || w[i] == ' ') {
        o.visible = false;
        return;
      }
      const d = 3.2,
        size = 0.34 * (wi == 3 ? 0.8 : 1);
      const slot = cam.position
        .clone()
        .addScaledVector(fwd, d)
        .addScaledVector(upv, 0.62)
        .addScaledVector(right, (xs[i] - tot / 2) * size);
      const src =
        wi == 0
          ? V(-0.5, 2.05, -0.6)
          : V(end.x + (h1(i * 3 + wi) - 0.5) * 4, 1 + h1(i + wi) * 1.6, (h1(i * 7 + wi) - 0.5) * 3);
      const k = sm(a + i * 0.035, a + 0.55 + i * 0.035, t),
        e = sm(b - 0.15 + i * 0.03, b + 0.5 + i * 0.03 + (wi == 3 ? 1 : 0), t);
      const p = src.lerp(slot, k).lerp(end, e);
      if (wi == 3) p.y += Math.sin(e * 3.14) * 0.8;
      o.set(p, size * (1 - e * 0.75), k * (1 - sm(0.75, 1, e)) * 1.1);
    });
  });
});
// ===== SCENE 01: people =====
const tk = ['H', 'G', 'J', 'Y', 'B', 'T', 'N'].map((id, i) => ({
  k: K[id],
  m: add(man()),
  t: i ? 19.2 + i * 0.22 : 18.15,
}));
on((t) =>
  tk.forEach((q, i) => {
    const s = pop(t, q.t, 22.7, 0.4) * 1.25;
    sc(q.m, s);
    q.m.position.set(q.k.x, Y0 + CH - 0.04, q.k.z);
    q.m.rotation.y = i
      ? Math.atan2(K.H.x - q.k.x, K.H.z - q.k.z) * sm(19.5, 21, t)
      : -1.1 * sm(19, 19.5, t) * (1 - sm(20, 20.6, t));
  }),
);
const hand = (k) => V(k.x, 1.12, k.z);
const tl = add(
  lines(
    [
      [0, 1],
      [0, 2],
      [0, 3],
      [0, 4],
      [1, 5],
      [3, 5],
      [2, 6],
      [4, 6],
      [1, 4],
      [2, 3],
    ].map(([a, b]) => arc(hand(tk[a].k), hand(tk[b].k), 0.1, 10)),
    0.02,
  ),
);
on((t) => tl.set(sm(20.2, 21.4, t), 1 - sm(22.3, 22.8, t)));
// network
const nd = tk.map((q) => hand(q.k));
for (let i = 0; i < 34; i++)
  nd.push(
    V(-0.4 + (h1(i * 2.1) - 0.5) * 8.5, 1 + h1(i * 5.3) * 0.5, -0.2 + (h1(i * 3.7) - 0.5) * 4.6),
  );
const eg = [];
nd.forEach((a, i) =>
  nd
    .map((b, j) => [a.distanceTo(b), j])
    .sort((p, q) => p[0] - q[0])
    .slice(1, 5)
    .forEach(([d, j]) => {
      if (i < j || !eg.some((e) => e[0] == j && e[1] == i)) eg.push([i, j]);
    }),
);
const nl = add(
  lines(
    eg.map(([a, b]) => [nd[a], nd[b]]),
    0.016,
    V(0.75, 0.55, 0.45),
  ),
);
on((t) => nl.set(sm(22.3, 23.8, t), 1 - sm(25, 25.7, t)));
const ng = nd.map((p, i) => {
  const o = glow(i % 4 == 1 ? COOL : WARM);
  on((t) =>
    o.set(
      p.clone().setY(p.y - sm(25, 25.8, t) * 0.6),
      0.5 + 0.12 * Math.sin(t * 4 + i),
      sm(22.2 + h1(i) * 0.9, 22.6 + h1(i) * 0.9, t) * (1 - sm(25.1, 25.8, t)) * 0.9,
    ),
  );
  return o;
});
// city
const city = [...'QWERTYUIOPASDFGHJKLZXCVBNM234567890']
  .filter((c, i) => h1(i * 1.7 + 3) > 0.22)
  .map((c, i) => {
    const k = K[c];
    const h =
      0.35 +
      Math.pow(h1(i * 4.1 + 2), 1.6) *
        2.3 *
        (1 - Math.min(0.75, Math.abs(k.x + 0.3) / 7)) *
        (k.z > 0.5 ? 0.35 : 1);
    k.city = h;
    k.ci = i;
    const w = new T.Mesh(
      new T.BoxGeometry(0.6, 1, 0.6),
      mat({ c: V(0.05, 0.057, 0.075), ro: 0.25, win: 11, seed: i }),
    );
    S.add(w);
    on((t) => {
      const u = cityH(k, t);
      w.visible = u > 0.01;
      w.scale.y = Math.max(u, 0.01);
      w.position.set(k.x, Y0 + u / 2, k.z);
    });
    return k;
  });
function cityH(k, t) {
  return k.city
    ? k.city * spr((t - 25.1 - k.ci * 0.03) / 1.1) * (1 - sm(28 + k.ci * 0.02, 29 + k.ci * 0.02, t))
    : 0;
}
// ===== SCENE 02 (P09-C05): globe key and offices =====
const mk = (w, h, l0, l1, b0, b1, reg) =>
  cv(w, h, (x) => {
    const pj = geoEquirectangular()
      .scale(w / (((l1 - l0) * Math.PI) / 180))
      .center([(l0 + l1) / 2, 0])
      .translate([w / 2, h / 2 + ((b0 + b1) / 2) * (h / (b1 - b0))])
      .precision(0.05);
    const p = geoPath(pj, x);
    x.fillStyle = '#000';
    x.fillRect(0, 0, w, h);
    const L = reg ? feature(c50, c50.objects.land) : feature(land110, land110.objects.land);
    x.globalCompositeOperation = 'lighter';
    x.beginPath();
    p(L);
    x.fillStyle = '#f00';
    x.fill();
    x.lineJoin = 'round';
    for (const [lw, c] of reg
      ? [
          [14, '#000014'],
          [7, '#000028'],
          [2.4, '#0000a0'],
        ]
      : [
          [6, '#000020'],
          [2, '#000090'],
        ]) {
      x.lineWidth = lw;
      x.strokeStyle = c;
      x.beginPath();
      p(L);
      x.stroke();
    }
    if (reg) {
      x.lineWidth = 1.6;
      x.strokeStyle = '#005000';
      x.beginPath();
      p(tmesh(us, us.objects.states, (a, b) => a !== b));
      x.stroke();
      x.lineWidth = 3;
      x.strokeStyle = '#00a000';
      x.beginPath();
      p(tmesh(c50, c50.objects.countries, (a, b) => a !== b));
      x.stroke();
    }
  });
const eW = mk(2048, 1024, -180, 180, -90, 90, 0),
  eR = mk(3840, 2240, -128, -32, 8, 64, 1);
const EM = new T.ShaderMaterial({
  uniforms: { ...G, uWd: { value: eW }, uRg: { value: eR }, uRot: { value: 0 } },
  vertexShader: VS,
  fragmentShader:
    LIB +
    `uniform sampler2D uWd,uRg;varying vec3 vP,vN,vO;varying vec2 vU;void main(){vec3 o=normalize(vO);
      float la=degrees(asin(o.y)),lo=degrees(atan(o.x,o.z));
 vec3 m=texture2D(uWd,vec2((lo+180.)/360.,(la+90.)/180.)).rgb;vec2 r=vec2((lo+128.)/96.,(la-8.)/56.);
      float e=min(min(r.x,1.-r.x),min(r.y,1.-r.y));if(e>0.)m=mix(m,texture2D(uRg,r).rgb,smoothstep(0.,
      .06,e));
 vec3 n=normalize(vN),v=normalize(cameraPosition-vP);vec3 c=shade(vP,n,mix(vec3(.02,.045,.09),vec3(.2,
      .27,.36),m.r),mix(.8,.75,m.r),1.2);
 c+=vec3(.2,.45,.85)*m.b*.7+vec3(.35,.5,.7)*m.g*.3;c+=vec3(.12,.3,.75)*pow(1.-max(dot(n,v),0.),3.)*.8;
      gl_FragColor=vec4(c,coc(vP));}`,
});
const earth = add(new T.Mesh(new T.SphereGeometry(GR, 96, 64), EM));
{
  const c = add(new T.Group());
  const a = put(new T.TorusGeometry(0.4, 0.035, 14, 64), warmM, 0, 0.2, 0, c),
    b = put(new T.CylinderGeometry(0.435, 0.47, 0.07, 56, 1, true), steel, 0, 0.17, 0, c);
  a.rotation.x = 1.5708;
  on((t) => {
    c.position.set(GC.x, Y0 + 0.02 - 0.15 * pr('@', t), GC.z);
  });
}
on((t) => {
  earth.position.set(GC.x, GC.y - 0.15 * pr('@', t), GC.z);
  const e = eo((t - 30) / 8.6);
  earth.rotation.y = -LO * 0.01745 - (1 - e) * 4.4 + (t > 52 ? (t - 52) * 0.05 : 0);
});
OFF.forEach(([n, la, lo, h, a], i) => {
  const g = new T.Group(),
    m = mat({
      c: V(0.35, 0.4, 0.5),
      ro: 0.3,
      win: 420,
      loc: 1,
      seed: i * 3,
      e: V(0.02, 0.02, 0.03),
    });
  put(new T.BoxGeometry(0.0085, h, 0.0085), m, 0, h / 2, 0, g);
  put(new T.BoxGeometry(0.006, h * 0.62, 0.006), m, 0.0077, h * 0.31, 0.002, g);
  if (!i) put(new T.BoxGeometry(0.006, h * 0.75, 0.006), m, -0.0077, h * 0.375, -0.002, g);
  put(new T.TorusGeometry(0.0135, 0.0007, 8, 40), warmM, 0, 0.0006, 0, g).rotation.x = 1.5708;
  if (!i) put(new T.CylinderGeometry(0.0005, 0.0005, 0.012, 6), steel, 0, h + 0.006, 0, g);
  g.children.forEach((c) => {});
  const nrm = lat(la, lo - LO, 1);
  g.position.copy(onG(la, lo));
  g.quaternion.setFromUnitVectors(V(0, 1, 0), nrm);
  S.add(g);
  const gl = glow();
  gl.material.depthTest = false;
  on((t) => {
    sc(g, t < 51 ? GS * 1.55 * spr((t - a) / 0.9) : 0);
    gl.set(
      onG(la, lo, GR + 0.004),
      0.05 * GS,
      (t < 50 ? 1 : 0) *
        sm(a - 0.1, a + 0.2, t) *
        (0.05 + 0.7 * Math.exp(-Math.max(0, t - a) * 2.5)),
    );
  });
});
const slerp = (a, b, h) =>
  [...Array(25)].map((_, i) => {
    const k = i / 24;
    const A = onG(OFF[a][1], OFF[a][2], 1).sub(GC),
      B = onG(OFF[b][1], OFF[b][2], 1).sub(GC);
    return A.lerp(B, k)
      .normalize()
      .multiplyScalar(GR + 0.004 + h * GS * Math.sin(k * 3.14159))
      .add(GC);
  });
[
  [0, 1, 40.1, 0.03],
  [1, 2, 41.4, 0.02],
  [2, 0, 42.4, 0.014],
  [0, 3, 42.7, 0.016],
  [3, 4, 44, 0.018],
  [4, 0, 45.2, 0.022],
  [3, 1, 45.6, 0.035],
].forEach(([a, b, t0, h]) => {
  const l = add(lines([slerp(a, b, h)], 0.0026 * GS));
  l.material.uniforms.uSp.value = 0.8;
  on((t) => l.set(sm(t0, t0 + 0.8, t), (t < 50) * 1.5));
});
// ===== SCENE 03 (P09-C02): phone, mail, government and talent keys =====
const seat = (i, f) => {
  const k = K['*' + i],
    g = new T.Group();
  S.add(g);
  const c = new T.Group();
  g.add(c);
  on((t) => {
    g.position.set(k.x, k.o.position.y + CH - 0.012, k.z);
    g.rotation.x = 0.13;
    f && f(t - 52.3 - i * 4, t, k.lit || 0);
  });
  return c;
};
{
  // phone key: the handset is the face of the button
  const pm = mat({ c: V(0.6, 0.64, 0.72), ro: 0.4 }),
    gm = mat({ c: V(0.7, 0.4, 0.18), ro: 0.35 });
  const g = seat(0, (x, t, l) => {
    pm.uniforms.uE.value.set(0.34, 0.17, 0.05).multiplyScalar(Math.min(1, l) * 0.6);
    gm.uniforms.uE.value.set(0.5, 0.24, 0.07).multiplyScalar(0.15 + l);
  });
  const ph = new T.Group();
  ph.rotation.set(-Math.PI / 2, 0, 0.62);
  ph.position.set(-0.035, 0.035, 0.06);
  ph.scale.setScalar(0.86);
  g.add(ph);
  const c = new T.QuadraticBezierCurve3(V(-0.3, 0, 0), V(0, 0.27, 0), V(0.3, 0, 0));
  put(new T.TubeGeometry(c, 36, 0.07, 18), pm, 0, 0, 0, ph);
  for (const s of [-1, 1]) {
    const e = put(new RB(0.21, 0.2, 0.17, 4, 0.055), pm, s * 0.315, -0.055, 0, ph);
    e.rotation.z = s * 0.5;
    const d = put(new RB(0.17, 0.035, 0.13, 3, 0.012), gm, s * 0.365, -0.15, 0, ph);
    d.rotation.z = s * 0.5;
  }
  const circ = [...Array(65)].map((_, i) =>
    V(Math.cos((i / 64) * 6.2832), 0, Math.sin((i / 64) * 6.2832)),
  );
  const ring = (t0, d, c, inw) => {
    const l = add(lines([circ], 0.022, c));
    l.material.uniforms.uBase.value = 1;
    l.material.uniforms.uSp.value = 0;
    on((t) => {
      const x = (t - t0) / d;
      if (x <= 0 || x >= 1) {
        l.visible = false;
        return;
      }
      const q = inw ? 1 - eo(x) * 0.0 - x : x;
      const R_ = 0.55 + 2.1 * (inw ? 1 - sm(0, 1, x) : eo(x));
      l.position.set(FX[0], 0.86, -3.3);
      l.scale.set(R_ * 1.08, 1, R_);
      l.set(
        1,
        (inw ? sm(0, 0.35, x) * (1 - sm(0.88, 1, x)) : sm(0, 0.06, x) * (1 - sm(0.35, 1, x))) * 1.1,
      );
    });
  };
  for (const o of [0, 0.22, 0.44]) ring(52.75 + o, 1.25, WARM, 0);
  for (const o of [0, 0.22, 0.44]) ring(54.35 + o, 1.15, COOL, 1);
}
function envelope() {
  const fold2 = [];
  const g = new T.Group(),
    w = 0.74,
    h = 0.46,
    pm = mat({ c: V(0.6, 0.64, 0.72), ro: 0.6, map: docT, side: T.DoubleSide }),
    bm = mat({ c: V(0.42, 0.47, 0.56), ro: 0.6, e: V(0.03, 0.035, 0.045), side: T.DoubleSide }),
    fm = mat({ c: V(0.8, 0.84, 0.92), ro: 0.5, e: V(0.07, 0.08, 0.1), side: T.DoubleSide });
  const pl = (y0, y1, m) => {
    const q = new T.PlaneGeometry(w, h);
    const u = q.attributes.uv;
    for (let i = 0; i < 4; i++) u.setY(i, lerp(y0, y1, u.getY(i)));
    return new T.Mesh(q, m);
  };
  const mid = pl(0.5, 1, pm);
  g.add(mid);
  const lo = new T.Group();
  lo.position.y = -h / 2;
  const l = pl(0, 0.5, pm);
  l.position.y = -h / 2;
  lo.add(l);
  const lb = pl(0, 0.5, bm);
  lb.position.set(0, -h / 2, -0.004);
  lo.add(lb);
  g.add(lo);
  g.thick = put(new RB(w, h, 0.07, 3, 0.014), bm, 0, 0, -0.042, g);
  g.thick.visible = false;
  const fl = new T.Group();
  fl.position.set(0, h / 2, 0);
  const s = new T.Shape();
  s.moveTo(-w / 2, 0);
  s.lineTo(w / 2, 0);
  s.lineTo(0.03, -h * 0.56);
  s.lineTo(-0.03, -h * 0.56);
  fl.add(new T.Mesh(new T.ShapeGeometry(s), fm));
  const sh = new T.Mesh(new T.ShapeGeometry(s), dark);
  sh.scale.set(1, 1.07, 1);
  sh.position.z = -0.004;
  fl.add(sh);
  for (const q of [-1, 1]) {
    const c = put(new T.PlaneGeometry(0.43, 0.007), dark, q * w * 0.27, -h * 0.79, 0.0, g);
    c.position.set(q * w * 0.265, -h * 0.27, 0.03);
    c.rotation.z = -q * 0.52 * -1 * -1;
    fold2.push(c);
  }
  g.add(fl);
  const seal = put(new T.CylinderGeometry(0.045, 0.045, 0.014, 24), warmM, 0, -h * 0.52, 0.008, fl);
  seal.rotation.x = 1.5708;
  g.fold = (f) => {
    lo.rotation.x = -Math.PI * 0.992 * sm(0, 0.5, f);
    lo.position.z = 0.006;
    const k = sm(0.45, 1, f);
    fl.visible = f > 0.45;
    fold2.forEach((c) => (c.visible = f > 0.52));
    seal.visible = k > 0.8;
    fl.rotation.x = lerp(3.1, 0, k);
    fl.position.z = lerp(-0.006, 0.04, k);
  };
  g.fold(0);
  return g;
}
{
  // mail key: the envelope is the face of the button
  const e = envelope(),
    card = put(
      new T.PlaneGeometry(0.66, 0.4),
      mat({ c: V(0.75, 0.78, 0.84), ro: 0.6, map: docT, em: 0.12, side: T.DoubleSide }),
      0,
      0,
      0.003,
      e,
    );
  e.thick.visible = true;
  const g = seat(1, (x, t) => {
    const op = sm(0.15, 0.75, x) * (1 - sm(2.1, 2.7, x));
    e.fold(1 - 0.5 * op);
    const o = sm(0.6, 1.25, x) * (1 - sm(1.5, 2.1, x));
    card.position.y = 0.36 * o;
    card.visible = o > 0.01;
  });
  e.rotation.x = -Math.PI / 2;
  e.position.set(0, 0.05, 0);
  e.scale.setScalar(1.17);
  g.add(e);
  const l = add(
    lines(
      [
        [
          V(FX[1], 0.5, -2.66),
          V(1.2, 0.5, -2.66),
          V(3, 0.5, -2.66),
          V(5, 0.5, -2.66),
          V(8.1, 0.5, -2.66),
        ],
      ],
      0.05,
    ),
  );
  l.material.uniforms.uBase.value = 0.6;
  on((t) => l.set(sm(58.7, 60, t), 1 - sm(60.3, 61, t)));
}
{
  // government key
  const parts = [];
  const g = seat(2);
  const bd = new T.Group();
  bd.rotation.set(-0.13, -0.12, 0);
  bd.position.set(0, -0.06, 0.02);
  bd.scale.setScalar(0.93);
  g.add(bd);
  const P = (ge, m, x, y, z, o) => {
    const q = put(ge, m, x, y, z, bd);
    parts.push([q, V(x, y, z), o]);
  };
  for (let i = 0; i < 3; i++)
    P(
      new T.BoxGeometry(0.86 - 0.07 * i, 0.035, 0.6 - 0.06 * i),
      lite,
      0,
      0.08 + i * 0.036,
      0,
      i * 0.05,
    );
  for (let i = 0; i < 6; i++)
    P(
      new T.CylinderGeometry(0.027, 0.032, 0.27, 16),
      lite,
      -0.29 + i * 0.116,
      0.305,
      0.17,
      0.25 + i * 0.06,
    );
  P(
    new T.BoxGeometry(0.56, 0.27, 0.26),
    mat({ c: V(0.3, 0.33, 0.4), ro: 0.5, win: 13, seed: 4, loc: 1 }),
    0,
    0.305,
    -0.04,
    0.2,
  );
  P(new T.BoxGeometry(0.72, 0.04, 0.46), lite, 0, 0.46, 0.0, 0.65);
  const s = new T.Shape();
  s.moveTo(-0.35, 0);
  s.lineTo(0.35, 0);
  s.lineTo(0, 0.13);
  P(new T.ExtrudeGeometry(s, { depth: 0.42, bevelEnabled: false }), lite, 0, 0.48, -0.2, 0.8);
  P(new T.CylinderGeometry(0.13, 0.14, 0.09, 28), lite, 0, 0.6, -0.02, 0.95);
  P(new T.SphereGeometry(0.125, 28, 16, 0, 6.3, 0, 1.57), steel, 0, 0.645, -0.02, 1.05);
  P(new T.CylinderGeometry(0.008, 0.008, 0.12, 8), warmM, 0, 0.82, -0.02, 1.15);
  on((t) => {
    const x = t - 60.3;
    parts.forEach(([q, b, o]) => {
      const e = sm(0.05, 0.4, x) * (1 - eo((x - 0.5 - o * 0.75) / 0.4)) * (x < 4 ? 1 : 0);
      q.position.set(b.x, b.y + (b.y - 0.06) * 1.15 * e, b.z);
    });
  });
  const d = put(
    new RB(0.26, 0.34, 0.012, 2, 0.005),
    mat({ c: V(0.6, 0.64, 0.72), ro: 0.5, map: docT, em: 0.1 }),
    0,
    0,
    0,
    S,
  );
  const c = curve([
    V(-0.75, 1.55, -1.7),
    V(0.05, 1.4, -2.1),
    V(0.75, 1.18, -2.6),
    V(1.1, 1.0, -3.02),
  ]);
  const l = add(lines([c], 0.018));
  [0, 1, 2].forEach((i) => {
    const r = put(new T.TorusGeometry(0.12 - 0.012 * i, 0.008, 10, 40), warmM, 0, 0, 0, S);
    r.position.copy(c[24 + i * 6]);
    r.lookAt(c[25 + i * 6]);
    on((t) => sc(r, pop(t, 62 + i * 0.12, 66, 0.3)));
  });
  on((t) => {
    const x = t - 60.35,
      k = sm(2, 3.5, x);
    const i = Math.min(39.99, k * 40);
    d.position.copy(c[i | 0]).lerp(c[(i | 0) + 1], i % 1);
    d.rotation.set(-0.2, 0.5, 0);
    d.visible = x > 1.7 && k < 0.995;
    d.scale.setScalar(Math.max(0.01, sm(1.7, 2, x) * (1 - 0.55 * k)));
    l.set(sm(1.7, 2.5, x), 1 - sm(63.9, 64.5, t));
  });
}
{
  // talent key
  const g = seat(3),
    h = new T.Group();
  h.rotation.x = -0.13;
  g.add(h);
  const m = man();
  m.scale.setScalar(1.0);
  m.position.y = 0;
  h.add(m);
  const rg = put(new T.TorusGeometry(0.17, 0.012, 10, 44), warmM, 0, 0.012, 0, h);
  rg.rotation.x = 1.5708;
  const PP = [
    [-0.4, 0, -0.14],
    [-0.25, 0, 0.2],
    [0.25, 0, 0.2],
    [0.4, 0, -0.14],
  ];
  PP.forEach((p, i) => {
    const q = man(V(0.35, 0.42, 0.55), V(0.02, 0.03, 0.05));
    h.add(q);
    on((t) => {
      const x = t - 64.3,
        k = x < 0 ? 0 : x > 6 ? 1 : spr((x - 0.7 - i * 0.17) / 0.8);
      sc(q, 0.72 * k);
      q.position.set(p[0], -0.03, p[2]);
      q.rotation.y = Math.atan2(-p[0], -p[2]) * sm(1.6, 2.2, x);
      const w = sm(2, 2.8, x);
      q.m.uniforms.uE.value.set(0.02 + 0.1 * w, 0.03 + 0.02 * w, 0.05 - 0.04 * w);
    });
  });
  const b = V(FX[3], Y0 + CH, -3.3),
    pt = (p) => b.clone().add(V(p[0], 0.3, p[2])),
    c = b.clone().add(V(0, 0.42, 0));
  const l = add(
    lines(
      [
        ...PP.map((p) => arc(c, pt(p), 0.1, 14)),
        arc(pt(PP[0]), pt(PP[1]), 0.05, 10),
        arc(pt(PP[1]), pt(PP[2]), 0.05, 10),
        arc(pt(PP[2]), pt(PP[3]), 0.05, 10),
      ],
      0.012,
    ),
  );
  on((t) => l.set(sm(66, 67.2, t), 1 - sm(70.2, 70.8, t)));
}
const mg = FX.map((x, i) =>
  curve([
    V(x, 0.12, -3.1),
    V(x + 0.3, 0.1, -2.65),
    V(4.6, 0.1, -2.5 + i * 0.06),
    V(5.0 + i * 0.07, 0.1, 0.5),
    V(6.5, 0.12, 1.5),
  ]),
);
const ml = add(lines(mg, 0.05));
on((t) => ml.set(sm(69.9, 72, t), 1 - sm(73, 74.5, t)));
// ===== SCENE 04 (P09-C03): four arrow keys =====
const AK = { u: V(6.5, 0.68, 1), l: V(5.5, 0.68, 2), r: V(7.5, 0.68, 2), d: V(6.5, 0.68, 2) };
const st4 = (p, a, b, f) => {
  const g = new T.Group();
  S.add(g);
  on((t) => {
    sc(g, pop(t, a, b));
    g.position.copy(p);
    g.position.y += aLift(p, t);
    f && f(t - a, g, t);
  });
  return g;
};
const AT0 = { u: 74.4, l: 78.4, r: 82.4, d: 86.4 };
function aLift(p, t) {
  for (const k in AK) if (AK[k] === p) return 0.22 * pop(t, AT0[k] - 0.1, AT0[k] + 4, 0.5);
  return 0;
}
{
  const hf = (x, z) =>
    0.05 +
    0.17 * Math.exp(-((x - 0.42) ** 2 + (z + 0.36) ** 2) * 9) +
    0.06 * Math.sin(x * 6 + 1) * Math.cos(z * 7) +
    0.09 * Math.exp(-((x + 0.3) ** 2 + (z + 0.4) ** 2) * 14);
  const ge = new T.PlaneGeometry(1.5, 1.3, 60, 52);
  ge.rotateX(-Math.PI / 2);
  const p = ge.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i),
      z = p.getZ(i);
    const e = Math.min(0.75 - Math.abs(x), 0.65 - Math.abs(z));
    p.setY(i, hf(x, z) * cl(e * 7) - 0.0);
  }
  ge.computeVertexNormals();
  const g = st4(AK.u, 74.5, 78.4);
  put(ge, mat({ c: V(0.17, 0.27, 0.26), ro: 0.75 }), 0, 0.05, 0, g);
  put(new RB(1.52, 0.06, 1.32, 3, 0.02), dark, 0, 0.03, 0, g);
  for (let i = 0; i < 16; i++) {
    const x = (h1(i * 3) - 0.5) * 1.25,
      z = (h1(i * 5 + 1) - 0.5) * 1.05;
    if (Math.abs(x - -z * 1.0) < 0.2) continue;
    const c = put(
      new T.ConeGeometry(0.035, 0.12, 8),
      mat({ c: V(0.1, 0.24, 0.19), ro: 0.8 }),
      x,
      0.1 + hf(x, z),
      z,
      g,
    );
  }
  const P = [
    [-0.55, 0.45],
    [-0.25, 0.3],
    [-0.05, 0.38],
    [0.12, 0.15],
    [-0.02, -0.05],
    [0.2, -0.2],
    [0.42, -0.36],
  ].map(([x, z]) => V(x, hf(x, z) + 0.075, z));
  const c = curve(P, 60);
  const l = lines([c], 0.015);
  l.material.uniforms.uBase.value = 0.9;
  g.add(l);
  const s = put(
    new T.CylinderGeometry(0.05, 0.05, 0.02, 24),
    warmM,
    -0.55,
    hf(-0.55, 0.45) * 0.8 + 0.06,
    0.45,
    g,
  );
  put(new T.CylinderGeometry(0.007, 0.007, 0.36, 8), lite, 0.42, hf(0.42, -0.36) + 0.22, -0.36, g);
  const fg = new T.PlaneGeometry(0.22, 0.13, 14, 1);
  const f = put(
    fg,
    mat({ c: V(0.9, 0.42, 0.12), ro: 0.5, e: V(0.4, 0.17, 0.04), side: T.DoubleSide }),
    0.535,
    hf(0.42, -0.36) + 0.33,
    -0.36,
    g,
  );
  on((t) => {
    const x = t - 74.5;
    l.set(sm(0.9, 2.7, x), 1.1);
    for (let i = 0; i < fg.attributes.position.count; i++) {
      const px = fg.attributes.position.getX(i);
      fg.attributes.position.setZ(i, (Math.sin(px * 22 - t * 7) * 0.018 * (px + 0.11)) / 0.11);
    }
    fg.attributes.position.needsUpdate = true;
    f.scale.setScalar(0.01 + eo((x - 2.4) / 0.5));
  });
}
function gear(r, m) {
  const s = new T.Shape(),
    n = 10;
  for (let i = 0; i < n * 4; i++) {
    const a = (i / (n * 4)) * 6.2832,
      q = i % 4 < 2 ? r : r * 0.8;
    s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * q, Math.sin(a) * q);
  }
  const h = new T.Path();
  h.absarc(0, 0, r * 0.35, 0, 6.29);
  s.holes.push(h);
  return new T.Mesh(
    new T.ExtrudeGeometry(s, {
      depth: 0.05,
      bevelEnabled: true,
      bevelSize: 0.006,
      bevelThickness: 0.006,
      bevelSegments: 2,
    }),
    m,
  );
}
{
  const g = st4(AK.l, 78.5, 82.4);
  for (const s of [-1, 1]) {
    const h = new T.Group();
    h.position.set(s * 0.42, 0.02, 0);
    const p = put(
      new RB(0.4, 0.03, 0.78, 3, 0.012),
      mat({ c: V(0.09, 0.1, 0.125), ro: 0.35 }),
      -s * 0.2,
      0,
      0,
      h,
    );
    g.add(h);
    on((t) => (h.rotation.z = -s * 2.3 * eo((t - 78.7) / 0.8)));
  }
  const ms = [
    [-0.42, -0.18],
    [0, -0.28],
    [0.42, -0.18],
  ].map(([x, z], i) => {
    const m = man(
      i == 1 ? undefined : V(0.3, 0.36, 0.46),
      i == 1 ? undefined : V(0.012, 0.02, 0.035),
    );
    g.add(m);
    on((t) => {
      const x_ = t - 78.5;
      sc(m, 0.95 * spr((x_ - 0.5 - i * 0.15) / 0.8) * (i == 1 ? 1 : 1 - 0.25 * sm(2, 2.6, x_)));
      m.position.set(
        x * (1 + 0.35 * (i != 1) * sm(1.9, 2.6, x_)),
        0.02,
        z + (i == 1 ? 0.3 * sm(1.8, 2.6, x_) : -0.12 * sm(1.9, 2.6, x_)),
      );
    });
    return m;
  });
  const ge = gear(0.13, steel),
    g2 = gear(0.08, warmM),
    lap = new T.Group();
  put(new RB(0.26, 0.014, 0.18, 2, 0.005), steel, 0, 0, 0, lap);
  const sr = put(
    new RB(0.26, 0.17, 0.012, 2, 0.005),
    mat({ c: V(0.1, 0.12, 0.16), ro: 0.3, e: V(0.1, 0.2, 0.34) }),
    0,
    0.085,
    -0.095,
    lap,
  );
  sr.rotation.x = -0.25;
  const wr = new T.Group();
  put(new RB(0.05, 0.26, 0.03, 2, 0.012), lite, 0, 0, 0, wr);
  const j = put(new T.TorusGeometry(0.055, 0.02, 10, 20, 4.4), lite, 0, 0.17, 0, wr);
  j.rotation.z = 2.5;
  [
    [ge, -0.62, 0.62, 0.05, -0.27, 0.34],
    [g2, -0.5, 0.5, 0.12, -0.15, 0.47],
    [lap, 0.6, 0.3, 0.25, 0.02, 0.08],
    [wr, 0.62, 0.6, 0, 0.27, 0.36],
  ].forEach(([o, x0, y0, z0, x1, y1], i) => {
    g.add(o);
    on((t) => {
      const x = t - 78.5,
        k = sm(1.9, 2.8, x);
      sc(o, spr((x - 0.8 - i * 0.12) / 0.8));
      o.position.set(
        lerp(x0, x1, k),
        lerp(y0, y1, k) + Math.sin(t * 2 + i) * 0.012,
        lerp(z0, 0.28 + (o == lap ? 0.12 : 0), k),
      );
      if (o == ge) o.rotation.z = t;
      if (o == g2) o.rotation.z = -t * 1.6;
      if (o == wr) o.rotation.z = -0.5;
    });
  });
}
const calT = cv(512, 512, (x) => {
  x.fillStyle = '#e6ebf3';
  x.fillRect(0, 0, 512, 512);
  x.fillStyle = '#c4762c';
  x.fillRect(0, 0, 512, 104);
  x.fillStyle = '#4a5a75';
  for (let r = 0; r < 5; r++)
    for (let c = 0; c < 7; c++) {
      x.fillStyle = r == 2 && c == 3 ? '#e07a1c' : r == 2 && c > 3 && c < 6 ? '#efb27a' : '#b3bfd1';
      x.beginPath();
      x.roundRect(30 + c * 66, 132 + r * 74, 52, 56, 8);
      x.fill();
    }
});
{
  const g = st4(AK.r, 82.5, 86.4);
  const c = new T.Group();
  c.position.set(-0.18, 0.03, -0.15);
  g.add(c);
  const pg = put(new RB(0.62, 0.6, 0.02, 2, 0.008), lite, 0, 0.3, 0, c);
  put(
    new T.PlaneGeometry(0.6, 0.58),
    mat({ c: V(0.8, 0.8, 0.8), ro: 0.6, map: calT, em: 0.1 }),
    0,
    0.3,
    0.0125,
    c,
  );
  for (const s of [-1, 1])
    put(new T.TorusGeometry(0.03, 0.008, 8, 20), steel, s * 0.18, 0.6, 0, c).rotation.y = 1.57;
  const ck = new T.Group();
  const f = put(new T.CylinderGeometry(0.19, 0.19, 0.035, 48), lite, 0, 0, 0, ck);
  f.rotation.x = 1.5708;
  put(new T.TorusGeometry(0.19, 0.018, 12, 48), warmM, 0, 0, 0, ck);
  for (let i = 0; i < 12; i++) {
    const a = i * 0.5236;
    put(
      new T.BoxGeometry(0.01, 0.025, 0.006),
      dark,
      Math.sin(a) * 0.155,
      Math.cos(a) * 0.155,
      0.02,
      ck,
    ).rotation.z = -a;
  }
  const hd = (l, w) => {
    const q = new T.Group();
    put(new T.BoxGeometry(w, l, 0.006), dark, 0, l / 2, 0.026, q);
    ck.add(q);
    return q;
  };
  const hh = hd(0.09, 0.016),
    mh = hd(0.135, 0.011);
  g.add(ck);
  const pin = new T.Group();
  put(new T.SphereGeometry(0.1, 28, 20), warmM, 0, 0.24, 0, pin);
  const cn = put(new T.ConeGeometry(0.088, 0.2, 28), warmM, 0, 0.12, 0, pin);
  cn.rotation.x = Math.PI;
  put(new T.SphereGeometry(0.04, 16, 12), lite, 0, 0.24, 0.075, pin);
  g.add(pin);
  const of = new T.Group();
  put(
    new T.BoxGeometry(0.17, 0.34, 0.17),
    mat({ c: V(0.08, 0.09, 0.12), ro: 0.3, win: 18, seed: 8 }),
    0,
    0.17,
    0,
    of,
  );
  const ho = new T.Group();
  put(
    new T.BoxGeometry(0.2, 0.12, 0.17),
    mat({ c: V(0.3, 0.33, 0.4), ro: 0.5, win: 14, seed: 2 }),
    0,
    0.06,
    0,
    ho,
  );
  const rf = put(new T.ConeGeometry(0.175, 0.1, 4), warmM, 0, 0.17, 0, ho);
  rf.rotation.y = 0.785;
  g.add(of, ho);
  const l = lines([arc(V(0.2, 0.36, 0.3), V(0.62, 0.2, 0.3), 0.18, 20)], 0.016);
  g.add(l);
  on((t) => {
    const x = t - 82.5;
    c.rotation.x = -1.5 * (1 - spr((x - 0.1) / 1.1));
    sc(ck, spr((x - 0.8) / 0.8));
    ck.position.set(-0.18, 0.92, -0.12);
    ck.rotation.y = 0.15;
    mh.rotation.z = -x * 3;
    hh.rotation.z = -x * 0.25 - 1;
    sc(pin, spr((x - 1.3) / 0.7));
    pin.position.set(0.42, 0.08 + 0.5 * (1 - eo((x - 1.3) / 0.35)), -0.18);
    sc(of, spr((x - 1.8) / 0.8));
    of.position.set(0.2, 0.03, 0.3);
    sc(ho, spr((x - 2) / 0.8));
    ho.position.set(0.62, 0.03, 0.3);
    l.set(sm(2.3, 2.9, x), 1);
  });
}
{
  const g = st4(AK.d, 86.5, 90.35);
  const sv = new T.Group();
  g.add(sv);
  for (let i = 0; i < 4; i++) {
    put(
      new RB(0.36, 0.095, 0.3, 3, 0.012),
      mat({ c: V(0.1, 0.12, 0.16), ro: 0.3 }),
      0,
      0.1 + i * 0.11,
      0,
      sv,
    );
    for (let j = 0; j < 4; j++)
      put(
        new T.SphereGeometry(0.009, 8, 6),
        mat({ e: j % 3 ? V(0.2, 0.5, 1) : V(1.3, 0.6, 0.15) }),
        -0.12 + j * 0.035,
        0.1 + i * 0.11,
        0.152,
        sv,
      );
  }
  const pan = [
    [0, 0, 0.42, 0],
    [0, 0, -0.42, 0],
    [0.42, 0, 0, 1.5708],
    [-0.42, 0, 0, 1.5708],
  ].map(([x, , z, r], i) => {
    const m = glass({ g: 0.35, k: 0.8 });
    const p = put(new RB(0.84, 0.74, 0.02, 2, 0.008), m, x, 0.4, z, g);
    p.rotation.y = r;
    p.renderOrder = 6;
    on((t) => {
      const k = eo((t - 87 - i * 0.1) / 0.5);
      p.position.y = 0.4 - 0.72 * (1 - k) * 0 + (1 - k) * 0.8;
      p.visible = k > 0.02;
      p.scale.y = Math.max(0.02, k);
    });
    return p;
  });
  const E = [];
  const q = 0.42;
  for (const [a, b] of [
    [-q, -q],
    [q, -q],
    [q, q],
    [-q, q],
  ])
    E.push([V(a, 0.03, b), V(a, 0.78, b)]);
  E.push([V(-q, 0.78, -q), V(q, 0.78, -q), V(q, 0.78, q), V(-q, 0.78, q), V(-q, 0.78, -q)]);
  const l = lines(E, 0.012);
  g.add(l);
  on((t) => l.set(sm(87.2, 88, t), 1));
  const lk = new T.Group();
  put(new RB(0.17, 0.14, 0.05, 3, 0.018), warmM, 0, 0, 0, lk);
  const sh = put(new T.TorusGeometry(0.055, 0.015, 10, 24, 3.1416), lite, 0, 0.07, 0, lk);
  put(new T.CylinderGeometry(0.016, 0.016, 0.055, 14), dark, 0, 0, 0.004, lk).rotation.x = 1.57;
  g.add(lk);
  on((t) => {
    sc(lk, spr((t - 88) / 0.7));
    lk.position.set(0, 0.4, 0.47);
    sh.position.y = 0.07 + 0.04 * (1 - sm(88.3, 88.5, t));
  });
  for (let i = 0; i < 3; i++) {
    const d = put(
      new RB(0.24, 0.31, 0.012, 2, 0.005),
      mat({ c: V(0.6, 0.64, 0.72), ro: 0.5, map: docT, em: 0.08 }),
      0,
      0,
      0,
      g,
    );
    on((t) => {
      const k = spr((t - 88.6 - i * 0.14) / 0.7);
      sc(d, k);
      d.position.set(0.68 + i * 0.05, 0.22 + i * 0.05, 0.32 - i * 0.13);
      d.rotation.y = -0.35;
    });
  }
  const rs = [0, 1].map((i) => {
    const p = [...Array(49)].map((_, j) => {
      const a = (j / 48) * 6.2832,
        r = 0.72 + i * 0.14;
      const s = Math.pow(Math.abs(Math.cos(a)), 0.5) * Math.sign(Math.cos(a)),
        c = Math.pow(Math.abs(Math.sin(a)), 0.5) * Math.sign(Math.sin(a));
      return V(s * r, 0.04, c * r);
    });
    const l = lines([p], 0.014, i ? COOL : WARM);
    g.add(l);
    on((t) => l.set(sm(89 - 0.0 + i * 0.15, 89.6 + i * 0.15, t), 1));
  });
}
const inqT = cv(1500, 900, (x, w, h) => {
  const g = x.createLinearGradient(0, 0, 0, h);
  g.addColorStop(0, '#1b2434');
  g.addColorStop(1, '#121926');
  x.fillStyle = g;
  x.fillRect(0, 0, w, h);
  x.strokeStyle = '#e0924a';
  x.lineWidth = 5;
  x.strokeRect(3, 3, w - 6, h - 6);
  x.fillStyle = '#fff';
  x.font = `600 96px ${FONT}`;
  x.fillText('Tell us what you’re', 100, 190);
  x.fillText('working toward.', 100, 300);
  x.fillStyle = '#c3cee0';
  x.font = `400 54px ${FONT}`;
  x.fillText('Use a guided email draft to share the', 100, 430);
  x.fillText('essentials. You can edit everything', 100, 502);
  x.fillText('before sending.', 100, 574);
  x.fillStyle = '#d98432';
  x.beginPath();
  x.roundRect(100, 670, 560, 130, 18);
  x.fill();
  x.fillStyle = '#0c0602';
  x.font = `600 56px ${FONT}`;
  x.fillText('Draft an inquiry →', 146, 753);
});
const inq = add(new T.Mesh(new RB(2, 1.2, 0.03, 3, 0.012), dark));
const inqF = put(
  new T.PlaneGeometry(1.98, 1.18),
  mat({ c: V(0.25, 0.25, 0.25), ro: 0.6, map: inqT, em: 0.95 }),
  0,
  0,
  0.017,
  inq,
);
const sl = add(
  lines(
    [AK.u, AK.l, AK.r, AK.d].map((p) =>
      curve(
        [
          p.clone().setY(0.75),
          p
            .clone()
            .lerp(V(6.5, 1.1, 1.5), 0.5)
            .add(V(0, 0.35, 0)),
          V(6.5, 1.2, 1.45),
        ],
        20,
      ),
    ),
    0.04,
  ),
);
on((t) => sl.set(sm(90.5, 91.1, t), 1 - sm(91.4, 91.9, t)));
on((t) => {
  const k = pop(t, 91, 99, 0.4),
    go = sm(92.9, 94.1, t);
  inq.position.set(lerp(6.5, 5.875, go), lerp(1.95, 0.32, go), lerp(1.3, 0.05, go));
  inq.rotation.x = lerp(-0.42, -1.5, go);
  sc(inq, t < 94.2 ? spr((t - 91) / 0.7) * lerp(1, 0.4, go) : 0);
});
// ===== SCENE 05 (P09-C04): Enter key, form, final envelope =====
const EN = V(5.875, 0, 0);
const lay = [];
{
  const w = 2.0;
  lay.push([put(new RB(w, 0.07, 0.86, 4, 0.03), steel, 0, 0, 0, S), 0.62, 0.3]);
  const gp = glass({ g: 1.2 });
  const p = put(new RB(w - 0.06, 0.08, 0.82, 4, 0.03), gp, 0, 0, 0, S);
  p.renderOrder = 6;
  lay.push([p, 0.98, 0.38]);
  const fr = new T.Group();
  S.add(fr);
  for (const s of [-1, 1]) {
    put(new RB(w, 0.06, 0.07, 3, 0.02), warmM, 0, 0, s * 0.4, fr);
    put(new RB(0.07, 0.06, 0.86, 3, 0.02), warmM, s * (w / 2 - 0.03), 0, 0, fr);
  }
  lay.push([fr, 1.24, 0.42]);
  const spg = new T.TubeGeometry(
    new T.CatmullRomCurve3(
      [...Array(90)].map((_, i) =>
        V(Math.cos(i * 0.5) * 0.13, (i / 89) * 0.5, Math.sin(i * 0.5) * 0.13),
      ),
    ),
    300,
    0.012,
    8,
  );
  const s = [-0.6, 0, 0.6].map((x) => put(spg, steel, 5.875 + x, 0.3, 0, S));
  on((t) => {
    const e = exp5(t);
    lay.forEach(([o, y, y0]) => {
      o.visible = e > 0.01;
      o.position.set(5.875, lerp(y0, y, e), 0);
    });
    s.forEach((o) => {
      o.visible = e > 0.01;
      o.scale.y = 0.05 + e * 0.6;
    });
  });
}
function exp5(t) {
  return sm(97, 98.6, t) * (1 - sm(113.2, 113.8, t));
}
const form = cv(1600, 1040, () => {});
const FI = [
  ['Full name', 'Alex Morgan', 104.3, 105.2, 0, 0, 1],
  ['Email', 'alex@example.com', 105.5, 106.5, 1, 0, 1],
  ['Phone number', '(410) 555-0142', 106.9, 107.8, 0, 1, 1],
  ['Service', 'AI use case', 108.2, 108.25, 1, 1, 1],
  ['Message', 'We need a small team to modernize our intake system.', 109, 111.9, 0, 2, 2],
];
let fst = '';
function drawForm(t) {
  const n = FI.map((f) => f[1].slice(0, Math.round(cl((t - f[2]) / (f[3] - f[2])) * f[1].length)));
  const act = FI.findIndex((f) => t > f[2] - 0.25 && t < f[3] + 0.25),
    hot = t > 112.3;
  const s = n.join('|') + act + hot + (act >= 0 && ((t * 2.5) | 0) % 2);
  if (s == fst) return;
  fst = s;
  const x = form.ctx,
    w = 1600;
  x.fillStyle = '#121927';
  x.fillRect(0, 0, w, 1040);
  x.strokeStyle = '#4a5f82';
  x.lineWidth = 4;
  x.strokeRect(2, 2, w - 4, 1036);
  x.fillStyle = '#fff';
  x.font = `600 78px ${FONT}`;
  x.fillText('Tell us about your requirements', 80, 132);
  FI.forEach((f, i) => {
    const X = 80 + f[4] * 740,
      Y = 200 + f[5] * 190,
      bw = f[6] == 2 ? 1440 : 700,
      bh = f[6] == 2 ? 150 : 98;
    x.fillStyle = '#a9b7cd';
    x.font = `500 36px ${FONT}`;
    x.fillText(f[0], X, Y + 28);
    x.fillStyle = '#1c2638';
    x.beginPath();
    x.roundRect(X, Y + 46, bw, bh, 14);
    x.fill();
    x.strokeStyle = act == i ? '#ffab5c' : '#3a4a66';
    x.lineWidth = act == i ? 5 : 3;
    x.stroke();
    x.fillStyle = '#fff';
    x.font = `500 44px ${FONT}`;
    x.fillText(n[i], X + 28, Y + 112);
    if (act == i && ((t * 2.5) | 0) % 2) {
      x.fillStyle = '#ffab5c';
      x.fillRect(X + 32 + x.measureText(n[i]).width, Y + 72, 4, 50);
    }
    if (i == 3) {
      x.strokeStyle = '#a9b7cd';
      x.lineWidth = 5;
      x.beginPath();
      x.moveTo(X + 632, Y + 88);
      x.lineTo(X + 648, Y + 104);
      x.lineTo(X + 664, Y + 88);
      x.stroke();
    }
  });
  x.fillStyle = hot ? '#f7a552' : '#d98432';
  x.beginPath();
  x.roundRect(80, 850, 470, 124, 18);
  x.fill();
  x.fillStyle = '#0c0602';
  x.font = `600 48px ${FONT}`;
  x.fillText('Prepare inquiry', 134, 929);
  form.needsUpdate = true;
}
const FC = V(5.875, 2.62, 0);
const fm = add(new T.Mesh(new RB(3.2, 2.08, 0.03, 3, 0.012), dark));
put(
  new T.PlaneGeometry(3.18, 2.067),
  mat({ c: V(0.2, 0.2, 0.2), ro: 0.6, map: form, em: 0.95 }),
  0,
  0,
  0.017,
  fm,
);
on((t) => {
  if (t < 98.8 || t > 114) {
    fm.visible = false;
    return;
  }
  fm.visible = true;
  drawForm(t);
  const k = sm(98.9, 100.2, t),
    e = sm(100, 101.8, t),
    c = sm(113, 113.8, t);
  const p = V(5.875, lerp(lerp(0.9, 2.0, k), FC.y, e), 0.78 * e).lerp(V(5.875, 0.8, 0), c);
  fm.position.copy(p);
  fm.rotation.x = lerp(-1.45, -0.03, e);
  const s = lerp(0.45, 1, e) * (1 - c * 0.85) * sm(98.8, 99, t);
  fm.scale.set(s, s, s);
});
const side = (o, x, y, a, s, f) => {
  S.add(o);
  on((t) => {
    sc(o, s * pop(t, a, 113.4, 0.35));
    o.position.set(5.875 + x, y, 0.15);
    f && f(o, t);
  });
};
side(man(), -2.2, 2.95, 104.4, 0.9);
{
  const e = envelope();
  e.fold(1);
  side(e, 2.3, 3.2, 105.6, 0.72, (o, t) => (o.rotation.y = -0.25 + 0.1 * Math.sin(t)));
}
{
  const g = new T.Group();
  const bs = [...Array(9)].map((_, i) =>
    put(new RB(0.035, 0.4, 0.035, 2, 0.012), warmM, (i - 4) * 0.062, 0, 0, g),
  );
  side(g, -2.3, 2.2, 107, 1, (o, t) =>
    bs.forEach(
      (b, i) =>
        (b.scale.y = 0.2 + 0.8 * Math.abs(Math.sin(t * 5 + i * 0.9)) * (1 - Math.abs(i - 4) / 6)),
    ),
  );
}
{
  const g = new T.Group();
  const N = [
    [0, 0],
    [0.2, 0.14],
    [-0.2, 0.13],
    [0.17, -0.17],
    [-0.18, -0.16],
  ];
  N.forEach(([x, y], i) =>
    put(new T.SphereGeometry(i ? 0.045 : 0.075, 20, 14), i ? steel : warmM, x, y, 0, g),
  );
  N.slice(1).forEach(([x, y]) => {
    const c = put(
      new T.CylinderGeometry(0.01, 0.01, Math.hypot(x, y), 8),
      lite,
      x / 2,
      y / 2,
      0,
      g,
    );
    c.rotation.z = Math.atan2(y, x) - 1.5708;
  });
  side(g, 2.3, 2.25, 108.25, 1, (o, t) => (o.rotation.y = Math.sin(t) * 0.5));
}
const fe = add(envelope());
fe.fold(1);
on((t) => {
  const s = pop(t, 114.15, 200, 0.4);
  sc(fe, s * 1.12);
  fe.thick.visible = true;
  fe.position.set(5.875, 0.76 - 0.15 * pr('Enter', t), 0.0);
  fe.rotation.set(-1.5708, 0, 0);
  fe.fold(sm(114.2, 115, t) * 0.55 + 0.45);
});
// ===== FINAL SCENE: trail of light =====
const rc = [];
for (let i = 0; i < 4; i++)
  rc.push(arc(V(...RECALL[i].slice(1)), V(...RECALL[i + 1].slice(1)), 1.5, 30));
rc.forEach((p, i) => {
  const l = add(lines([p], 0.035));
  l.material.uniforms.uBase.value = 0.8;
  on((t) => l.set(sm(119.2 + i, 120.2 + i, t), 1.1));
});
const fg5 = RECALL.map((r, i) => {
  const o = glow();
  on((t) =>
    o.set(
      V(...r.slice(1)),
      2.2,
      sm(r[0] - 0.1, r[0] + 0.15, t) * (0.4 + 0.8 * Math.exp(-Math.max(0, t - r[0]) * 2)),
    ),
  );
  return o;
});
const zones = (k) =>
  k.id.length == 1 && /[A-Z]/.test(k.id)
    ? 0
    : k.id == '@'
      ? 1
      : k.id[0] == '*'
        ? 2
        : '↑↓←→'.includes(k.id)
          ? 3
          : k.id == 'Enter'
            ? 4
            : -1;
// ---------- camera: t, pos, target, focus-dist override(0=auto), aperture, fov
const CK = [
  [0, 1.35, 1.3, 2.75, 0.78, 0.55, 1.05, 2.6, 30],
  [2.4, 1.25, 1.4, 3.0, 0.72, 0.55, 1.0, 2.6, 30],
  [3.6, 1, 1.5, 3.6, -1.6, 0.4, 0.3, 2.2, 32],
  [4.9, -3.6, 1.9, 4.6, -4.6, 0.3, 0.6, 1.8, 32],
  [6.4, -0.6, 2.8, 3.6, 0.4, 0.2, -2.2, 1.6, 32],
  [7.8, 3.6, 4.4, 6.2, 4, 0.1, -0.2, 1, 33],
  [8.9, 1.0, 10.2, 11.6, 0.1, 0, -0.3, 0.5, 36],
  [9.9, 0, 10.4, 12, 0, 0, -0.3, 0.5, 36],
  [11.4, -1.7, 1.25, 3.1, -0.9, 0.85, -0.4, 2.6, 32],
  [13, -1.4, 1.18, 3.0, -0.8, 1.15, -0.6, 2.2, 33],
  [14.6, -1.1, 1.5, 3.7, -0.5, 1.9, -0.6, 1.7, 35],
  [16.2, -0.8, 1.75, 3.8, -0.45, 1.75, -0.5, 1.6, 34],
  [17.9, -0.7, 1.75, 3.3, -0.3, 1.15, 0, 2, 32],
  [19, -0.6, 1.8, 3.4, -0.25, 1.15, 0, 1.9, 32],
  [21.8, 0.5, 2.5, 5.0, -0.2, 1.0, -0.1, 1.2, 32],
  [23.4, -0.1, 6.6, 3.2, -0.3, 0.8, -0.3, 0.6, 34],
  [24.8, -0.3, 7.4, 2.0, -0.35, 0.8, -0.35, 0.6, 34],
  [26.2, -2.6, 1.35, 4.3, -0.4, 1.45, -1, 1.1, 36],
  [28, -3.6, 3.1, 7.2, -0.8, 1.2, -0.8, 0.8, 35],
  [29.4, -5.2, 2.6, 6.2, -4.6, 1.0, 1.4, 1.2, 34],
  [31.2, -5.2, 2.7, 5.4, -5.9, 0.6, 1.9, 1.4, 31],
  [32.8, -5.45, 2.0, 4.5, -6.0, 0.68, 2, 1.6, 30],
  [35, -5.7, 1.55, 4.1, -6.05, 0.72, 2, 1.5, 30],
  [37.2, -6.0, 1.2, 3.1, -6.12, 0.85, 2.1, 1.2, 31],
  [39.4, -6.22, 1.0, 3.08, -6.09, 0.9, 2.1, 0.22, 30],
  [42.5, -6.34, 1.0, 3.02, -6.08, 0.905, 2.1, 0.22, 30],
  [45.5, -6.0, 1.02, 3.02, -6.1, 0.91, 2.1, 0.22, 30],
  [47.3, -5.98, 1.1, 3.12, -6.11, 0.86, 2.1, 0.3, 31],
  [48.5, -6.1, 0.85, 2.75, -6.1, 0.55, 2.0, 1, 40],
  [49.2, -6.0, 0.05, 2.35, -5.6, -0.2, 1.2, 1, 46],
  [49.9, -4.6, -0.24, 1.1, -2.5, -0.27, -0.6, 1, 50],
  [50.8, -0.9, -0.24, -1.4, 0.5, -0.2, -2.8, 1, 48],
  [51.5, 0.4, 0.35, -2.3, 0.2, 0.75, -3.5, 1, 44],
  [52.7, -2.095, 2.55, -1.35, -1.675, 0.7, -3.12, 1.3, 33],
  [55.6, -1.965, 2.49, -1.43, -1.645, 0.7, -3.12, 1.3, 33],
  [56.8, -0.845, 2.55, -1.35, -0.425, 0.7, -3.12, 1.3, 33],
  [59.6, -0.715, 2.49, -1.43, -0.395, 0.7, -3.12, 1.3, 33],
  [60.9, 0.425, 1.85, -0.95, 0.785, 0.98, -3.25, 1.3, 33],
  [63.6, 0.555, 1.79, -1.03, 0.815, 0.98, -3.25, 1.3, 33],
  [64.9, 1.675, 1.85, -0.95, 2.035, 0.98, -3.25, 1.3, 33],
  [67.7, 1.805, 1.79, -1.03, 2.065, 0.98, -3.25, 1.3, 33],
  [69.3, 0.5, 3.5, 1.5, 0.5, 0.7, -2.9, 0.9, 34],
  [70.4, 2.4, 3.4, 2.2, 2.6, 0.5, -1.8, 0.9, 34],
  [72, 6.0, 4.6, 3.9, 6.2, 0.6, 1.3, 1, 33],
  [73.4, 6.2, 5.4, 3.5, 6.2, 0.6, 2.0, 1, 33],
  [75, 5.7, 2.1, 3.7, 6.3, 1.1, 1, 1.7, 32],
  [77.6, 5.95, 1.95, 3.55, 6.32, 1.15, 0.95, 1.7, 32],
  [79, 4.5, 1.85, 4.55, 5.2, 1.2, 2, 1.8, 32],
  [81.6, 4.75, 1.7, 4.6, 5.2, 1.2, 2, 1.8, 32],
  [83, 7.7, 1.75, 4.75, 7.2, 1.25, 2, 1.8, 32],
  [85.6, 7.5, 1.8, 4.7, 7.2, 1.27, 2, 1.8, 32],
  [87, 6.5, 1.3, 4.7, 6.2, 1.05, 2, 1.8, 32],
  [89.4, 6.15, 1.5, 4.65, 6.25, 1.08, 2, 1.8, 32],
  [90.6, 6.5, 3.5, 5.4, 6.5, 1.1, 1.6, 1, 32],
  [91.6, 6.5, 3.0, 4.7, 6.5, 1.75, 1.3, 0.9, 32],
  [93, 6.5, 2.95, 4.6, 6.5, 1.75, 1.3, 0.9, 32],
  [94.4, 5.4, 1.7, 3.5, 5.9, 0.6, 0.1, 1.4, 32],
  [97, 4.5, 1.25, 2.9, 5.85, 0.65, 0, 1.4, 32],
  [99, 4.4, 1.7, 3.7, 5.85, 1.15, 0, 1.1, 33],
  [100.6, 5.1, 2.3, 4.8, 5.87, 1.75, 0, 0.9, 33],
  [103, 5.875, 2.7, 5.6, 5.875, 2.38, 0, 0.8, 33],
  [113, 5.875, 2.7, 5.5, 5.875, 2.38, 0, 0.8, 33],
  [114.1, 5.6, 2.9, 3.1, 5.87, 0.7, 0, 1.2, 33],
  [115.8, 5.55, 3.0, 3.15, 5.87, 0.7, 0, 1.2, 33],
  [118.8, 1.0, 11.6, 10.4, 0.3, 0.2, -0.4, 0.5, 36],
  [123.6, -0.5, 11.8, 10.2, 0, 0.2, -0.2, 0.4, 36],
  [128, 0, 10.6, 12.2, 0, 0, 0, 0.4, 36],
];
const AMB = [
  [0, 0.02],
  [1.5, 0.03],
  [3, 0.16],
  [7, 0.3],
  [10, 0.55],
  [14, 0.6],
  [24, 0.55],
  [27, 0.75],
  [31, 0.8],
  [38, 0.9],
  [48, 0.7],
  [52, 0.75],
  [72, 0.8],
  [94, 0.6],
  [97, 0.7],
  [104, 0.6],
  [114, 0.6],
  [116, 0.9],
  [120, 1.5],
  [128, 1.5],
];
const SI = [
  [0, 0],
  [1.5, 0],
  [1.9, 0.9],
  [8, 0.8],
  [12, 0.55],
  [14, 0.5],
  [18, 0.35],
  [24, 0.12],
  [28, 0.3],
  [31, 0.3],
  [35.5, 0.12],
  [37.5, 0.004],
  [47, 0.004],
  [48.6, 0.2],
  [50, 0.5],
  [52.5, 0.28],
  [70, 0.3],
  [74, 0.35],
  [91, 0.25],
  [94, 0.6],
  [97, 0.7],
  [102, 0.25],
  [113, 0.25],
  [114, 1.1],
  [116, 0.4],
  [128, 0.4],
];
const SS = [
  [0, 0],
  [1.5, 0],
  [1.8, 1.3],
  [8, 1.1],
  [14, 1.1],
  [18, 0.7],
  [24, 0.5],
  [30, 0.9],
  [34, 0.5],
  [37.5, 0.1],
  [46.5, 0.09],
  [48.3, 0.5],
  [50, 0.8],
  [53, 0.5],
  [70, 0.6],
  [91, 0.6],
  [94, 0.9],
  [97, 0.4],
  [101, 0.02],
  [113, 0.02],
  [114.2, 0.9],
  [115.5, 0.0],
  [118.6, 0],
  [119.2, 1.1],
  [128, 0.9],
];
// ---------- post
const rt = new T.WebGLRenderTarget(W, H, { type: T.HalfFloatType, samples: window.SMP ?? 4 }),
  q = (k) => new T.WebGLRenderTarget(W / k, H / k, { type: T.HalfFloatType, depthBuffer: false });
const A1 = q(4),
  A2 = q(4),
  B1 = q(8),
  B2 = q(8),
  oc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1),
  fs = new T.Mesh(new T.PlaneGeometry(2, 2)),
  PS = new T.Scene();
fs.frustumCulled = false;
PS.add(fs);
const PV = `varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`;
const pm = (u, f) =>
  new T.ShaderMaterial({
    uniforms: u,
    vertexShader: PV,
    fragmentShader: 'varying vec2 u;' + f,
    depthTest: false,
    depthWrite: false,
  });
const down = pm(
  { a: { value: null }, s: { value: new T.Vector2() } },
  `uniform sampler2D a;uniform vec2 s;void main(){vec3 c=vec3(0.);for(int i=0;i<4;
      i++){vec2 o=vec2(float(i%2)*2.-1.,float(i/2)*2.-1.);c+=min(texture2D(a,u+o*s).rgb,vec3(6.));
      }gl_FragColor=vec4(c*.25,1.);}`,
);
const blur = pm(
  { a: { value: null }, s: { value: new T.Vector2() } },
  `uniform sampler2D a;uniform vec2 s;void main(){vec3 c=texture2D(a,u).rgb*.2;float w=.2;for(int i=1;
      i<6;i++){float g=.2*exp(-float(i*i)*.1);c+=(texture2D(a,u+s*float(i))
      .rgb+texture2D(a,u-s*float(i)).rgb)*g;w+=2.*g;}gl_FragColor=vec4(c/w,1.);}`,
);
const comp = pm(
  {
    a: { value: rt.texture },
    b: { value: A1.texture },
    c: { value: B1.texture },
    uT: G.uT,
    uD: { value: 0 },
    uX: { value: 1 },
  },
  `uniform sampler2D a,b,c;uniform float uT,uD,uX;float h(vec2 p)
      {return fract(sin(dot(p,vec2(12.98,78.2))+uT*7.)*43758.5);}
void main(){vec4 s=texture2D(a,u);vec3 m=texture2D(b,u).rgb,l=texture2D(c,u).rgb;float k=s.a;
      vec3 x=mix(s.rgb,m,smoothstep(.02,.4,k));x=mix(x,l,smoothstep(.45,1.,k)*.75);
x+=m*.07+l*.13;float v=length((u-.5)*vec2(1.1,1.));x*=1.-smoothstep(.35,.85,v)*.6;
      x*=1.-uD*.6*smoothstep(.62,.0,u.y)*smoothstep(.95,.1,u.x);
x*=1.55*uX;x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);x=pow(clamp(x,0.,1.),vec3(1./2.2));x=mix(x,
      x*x*(3.-2.*x),.25);x+=(h(gl_FragCoord.xy)-.5)*.018;gl_FragColor=vec4(x,1.);}`,
);
const pass = (m, to) => {
  fs.material = m;
  R.setRenderTarget(to);
  R.render(PS, oc);
};
// ---------- overlay text
const OS = new T.Scene(),
  ocam = new T.OrthographicCamera(0, W, H, 0, -1, 1);
const TX = [];
function label(t0, t1, ls, o = {}) {
  const pad = 20,
    LH = ls.map((l) => l[1] * 1.22);
  const h = LH.reduce((a, b) => a + b, 0) + pad * 2,
    w = o.w || 1500;
  const tx = cv(w, Math.ceil(h), (x) => {
    let y = pad;
    ls.forEach(([s, z, wt, c], i) => {
      x.font = `${wt} ${z}px ${FONT}`;
      x.fillStyle = c || '#fff';
      x.shadowColor = 'rgba(0,0,0,.65)';
      x.shadowBlur = 14;
      x.textAlign = o.al || 'left';
      x.fillText(s, o.al == 'center' ? w / 2 : o.al == 'right' ? w - pad : pad, y + z);
      y += LH[i];
    });
  });
  tx.minFilter = T.LinearFilter;
  tx.generateMipmaps = false;
  const m = new T.Mesh(
    new T.PlaneGeometry(w, Math.ceil(h)),
    new T.MeshBasicMaterial({
      map: tx,
      transparent: true,
      depthTest: false,
      premultipliedAlpha: false,
      toneMapped: false,
    }),
  );
  OS.add(m);
  let ln = null;
  if (o.ln) {
    ln = new T.Mesh(
      new T.PlaneGeometry(1, 2.5),
      new T.MeshBasicMaterial({
        color: 0xffc890,
        transparent: true,
        depthTest: false,
        toneMapped: false,
      }),
    );
    OS.add(ln);
  }
  TX.push({ ln, m, t0, t1, w, h: Math.ceil(h), o, fi: o.fi ?? 0.5 });
}
const big = (a, b, s, sub) =>
  label(a, b, [[s, 82, 600]].concat(sub ? [].concat(sub).map((x) => [x, 44, 400, '#d3dcea']) : []));
label(6.9, 9.7, [['Every connection starts with a key.', 82, 600]]);
big(10.6, 12.9, 'Start with the need');
big(13.2, 15.9, 'Not the solution');
big(17.0, 19.1, 'One specialist');
big(19.4, 21.9, 'A delivery team');
big(22.5, 24.9, 'An AI use case');
big(25.8, 28.3, 'An infrastructure program');
big(30.8, 35, 'Our Global Presence');
big(51.7, 53.1, 'The right conversation starts here');
big(53.3, 56, '+1 (410) 775-5999', 'Speak with the MindPROS team.');
big(56.9, 60, 'info@mind-pros.com', 'General inquiries and project discussions.');
big(60.9, 64, 'Contract inquiry', ['Email the team about', 'public-sector requirements.']);
big(64.9, 68, 'hr@mind-pros.com', 'Career and talent network inquiries.');
big(68.4, 70.8, 'The right conversation starts here');
big(72.1, 74.2, 'Give the team enough to act');
label(74.9, 78.1, [
  ['What are you trying', 82, 600],
  ['to achieve?', 82, 600],
  ['Business or mission outcome', 44, 400, '#d3dcea'],
]);
label(78.9, 82.1, [
  ['What expertise', 82, 600],
  ['do you require?', 82, 600],
  ['Capability or role', 44, 400, '#d3dcea'],
]);
label(82.9, 86.1, [
  ['When, where and how', 74, 600],
  ['should the work happen?', 74, 600],
  ['Timing, location and engagement', 44, 400, '#d3dcea'],
]);
label(86.9, 90.1, [
  ['What limitations', 82, 600],
  ['must be considered?', 82, 600],
  ['Constraints', 44, 400, '#d3dcea'],
]);
big(95.2, 98.8, 'Tell us about your requirements');
label(124.2, 129, [['Your message is ready to send.', 82, 600]]);
const v3 = V();
OFF.forEach(([n, la, lo, h, a], i) =>
  label(a + 0.15, 47.6, [[n, i ? 44 : 52, 600]], {
    w: 460,
    al: ['left', 'right', 'left', 'right', 'left'][i],
    fi: 0.3,
    at: () => onG(la, lo, GR + h * 1.55 * GS * 0.8),
    dx: [230, -200, 210, -220, 190][i],
    dy: [-30, 10, -110, 85, 60][i],
    ln: 1,
  }),
);
// ---------- frame
window.renderAt = (t, ow) => {
  G.uT.value = t;
  const c = [1, 2, 3, 4, 5, 6, 7, 8].map((j) => pch(CK, j, t));
  cam.fov = c[7];
  cam.position.set(c[0], c[1], c[2]);
  const dn = Math.min(1, cam.position.distanceTo(V(c[3], c[4], c[5])) / 3);
  const nz = (a, b) => (Math.sin(t * a) + Math.sin(t * a * 1.7 + b)) * 0.006 * dn;
  cam.position.x += nz(0.7, 1);
  cam.position.y += nz(0.9, 2);
  cam.lookAt(c[3], c[4], c[5]);
  cam.updateProjectionMatrix();
  cam.updateMatrixWorld();
  cam.matrixWorld.extractBasis(right, upv, fwd);
  fwd.negate();
  G.uF.value = cam.position.distanceTo(V(c[3], c[4], c[5]));
  G.uAp.value = c[6];
  G.uAmb.value = pch(AMB, 1, t);
  const sp = sigAt(t);
  G.uSig.value.copy(sp);
  G.uSigI.value = pch(SI, 1, t) * (1 + 0.05 * Math.sin(t * 9));
  const ss = pch(SS, 1, t);
  sigG.set(sp, ss, ss > 0.01 ? 1.1 : 0);
  tail.forEach((o, i) => {
    const p = sigAt(Math.max(0, t - (i + 1) * 0.035));
    const mv = cl((p.distanceTo(sp) * 3) / Math.max(ss, 0.1));
    o.set(p, ss * (0.6 - 0.03 * i), ss > 0.01 && t > 1.8 ? mv * 0.35 * (1 - i / 14) : 0);
  });
  for (const l of G.uL.value) l.w = 0;
  if (t > 52 && t < 71) {
    const i = Math.min(3, ((t - 52.2) / 4) | 0);
    G.uL.value[0].set(lerp(FX[0], FX[3], sm(56, 65, t)) - 0.9, 2.5, -2.0, 1.0 * pop(t, 52.4, 71));
    G.uLC.value[0].set(0.75, 0.85, 1);
  }
  if (t > 74 && t < 90.5) {
    const p = [AK.u, AK.l, AK.r, AK.d][Math.min(3, ((t - 74.2) / 4) | 0)];
    G.uL.value[0].set(p.x - 0.9, 2.6, p.z + 1.2, 1.3 * pop(t, 74.2, 90.4));
    G.uLC.value[0].set(0.85, 0.92, 1);
  }
  if (t > 39 && t < 49) {
    G.uL.value[0].set(-6.85, 1.5, 2.7, 0.26);
    G.uLC.value[0].set(0.8, 0.9, 1);
  }
  if (t > 16 && t < 29) {
    G.uL.value[0].set(-2, 3.2, 2.2, 0.9 * pop(t, 16.5, 29));
    G.uLC.value[0].set(0.7, 0.82, 1);
  }
  if (t > 97 && t < 118) {
    G.uL.value[0].set(4.2, 2.8, 2.4, 1.1 * pop(t, 97, 118));
    G.uLC.value[0].set(0.8, 0.88, 1);
  }
  keys.forEach((k) => {
    let p = 0;
    for (const a of k.ps) {
      const x = t - a;
      if (x > -0.06 && x < 0.45) p = Math.max(p, x < 0 ? sm(-0.06, 0, x) : 1 - sm(0.1, 0.36, x));
    }
    let y = Y0 - 0.15 * p + cityH(k, t);
    if ('↑←→↓'.includes(k.id) && k.id) {
      const q = { '↑': AK.u, '←': AK.l, '→': AK.r, '↓': AK.d }[k.id];
      y += aLift(q, t);
    }
    let l = 0;
    for (const a of k.pass) {
      const x = t - a;
      if (x > 0) l = Math.max(l, Math.min(1, x / 0.2) * (0.1 + 0.75 * Math.exp(-x / 1.1)));
    }
    for (const a of k.ps) {
      const x = t - a;
      if (x > -0.03)
        l = Math.max(
          l,
          Math.min(1, (x + 0.03) / 0.06) * (0.12 + 1.1 * Math.exp(-Math.max(0, x) / 0.6)),
        );
    }
    if (k.city) l = Math.max(l, 0.5 * sm(25.2, 26, t) * (1 - sm(28, 29.5, t)));
    if (t > 104 && t < 113 && k.id.length == 1) {
      const x = t - 104.2;
      const f = h1(Math.floor(x * 7) * 3.1 + k.x * 9.7 + k.z * 5.3);
      if (FI.some((f) => t > f[2] && t < f[3]) && f > 0.93)
        l = Math.max(l, 0.5 * (1 - ((x * 7) % 1)));
    }
    if (k.id == 'Enter') {
      l = sm(95.3, 96.6, t) * 0.75;
      if (t > 113.9) l = Math.max(l, 0.6 + 0.8 * Math.exp(-(t - 113.95)));
      y += 1.18 * exp5(t) * 1;
      k.o.rotation.x = 0.0;
    }
    if (t > 113.95 && k.id != 'Enter') {
      const d = Math.hypot(k.x - 5.875, k.z),
        x = t - 113.95 - d / 5.5;
      if (x > 0) l = Math.max(l, Math.min(1, x / 0.12) * (0.32 + 0.8 * Math.exp(-x * 2.2)));
    }
    const zn = zones(k);
    if (t > 119 && zn >= 0) {
      const x = t - RECALL[zn][0] - Math.hypot(k.x - RECALL[zn][1], k.z - RECALL[zn][3]) * 0.05;
      if (x > 0) l = Math.max(l, Math.min(1, x / 0.15) * (0.7 + 0.6 * Math.exp(-x * 2)));
    }
    k.o.position.y = y;
    k.m.uniforms.uLit.value = l;
    k.lit = l;
  });
  for (const f of ups) f(t);
  for (const o of glowS) o.quaternion.copy(cam.quaternion);
  for (const o of CL) o.quaternion.copy(cam.quaternion);
  R.setRenderTarget(rt);
  R.setClearColor(0x010203, 1);
  R.setClearAlpha(1);
  R.clear();
  R.render(S, cam);
  down.uniforms.a.value = rt.texture;
  down.uniforms.s.value.set(1 / W, 1 / H);
  pass(down, A1);
  const bl = (a, b, k, r) => {
    blur.uniforms.a.value = a.texture;
    blur.uniforms.s.value.set((k / W) * r, 0);
    pass(blur, b);
    blur.uniforms.a.value = b.texture;
    blur.uniforms.s.value.set(0, (k / H) * r);
    pass(blur, a);
  };
  bl(A1, A2, 4, 0.6);
  down.uniforms.a.value = A1.texture;
  down.uniforms.s.value.set(2 / W, 2 / H);
  pass(down, B1);
  bl(B1, B2, 8, 1.3);
  let D = 0;
  TX.forEach((x) => {
    const a = sm(x.t0, x.t0 + x.fi, t) * (1 - sm(x.t1 - 0.4, x.t1, t));
    x.m.visible = a > 0.003;
    x.m.material.opacity = a;
    if (x.ln) {
      x.ln.visible = x.m.visible;
      x.ln.material.opacity = a * 0.85;
    }
    if (a <= 0.003) return;
    if (x.o.at) {
      v3.copy(x.o.at()).project(cam);
      const px = (v3.x * 0.5 + 0.5) * W + x.o.dx,
        py = (v3.y * 0.5 + 0.5) * H + x.o.dy;
      if (x.ln) {
        const X0 = (v3.x * 0.5 + 0.5) * W,
          Y0_ = (v3.y * 0.5 + 0.5) * H,
          X1 = px + (x.o.dx > 0 ? 8 : -8),
          Y1 = py - 6;
        x.ln.position.set((X0 + X1) / 2, (Y0_ + Y1) / 2, 0);
        x.ln.scale.set(Math.hypot(X1 - X0, Y1 - Y0_), 1, 1);
        x.ln.rotation.z = Math.atan2(Y1 - Y0_, X1 - X0);
      }
      x.m.position.set(
        px + (x.o.al == 'center' ? 0 : x.o.al == 'right' ? -x.w / 2 : x.w / 2),
        py,
        0,
      );
    } else {
      D = Math.max(D, a);
      x.m.position.set(100 + x.w / 2, 84 + x.h / 2, 0);
    }
  });
  comp.uniforms.uD.value = D;
  comp.uniforms.uX.value = sm(0, 0.8, t) * (1 - sm(127.3, 128, t));
  pass(comp, null);
  R.render(OS, ocam);
  if (ow === 0) return; // live preview: draw only, no image encoding
  if (ow) {
    const c = (window._c ??= document.createElement('canvas'));
    c.width = ow;
    c.height = (ow * 9) / 16;
    c.getContext('2d').drawImage(R.domElement, 0, 0, ow, (ow * 9) / 16);
    return c.toDataURL('image/jpeg', 0.88);
  }
  return R.domElement.toDataURL('image/jpeg', 0.93);
};
window.CUES = {
  press: keys.flatMap((k) => k.ps.map((t) => [k.id, t])),
  off: OFF.map((o) => o[4]),
  type: FI.map((f) => [f[2], f[3], f[1].length]),
};
window.TIMELINE = {
  duration: 128,
  scenes: { intro: 0, 'P09-C01': 10, 'P09-C05': 30, 'P09-C02': 50, 'P09-C03': 72, 'P09-C04': 94,
      final: 116 },
};
window.READY = 1;
