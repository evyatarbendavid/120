import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { SSRPass } from 'three/addons/postprocessing/SSRPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const params = new URLSearchParams(location.search);
const capture = params.has('capture');

// ---------- layers: the ten words ----------
export const LAYERS = [
  ['blender', 'Blender', 'קופסאות הופכות למכוניות שנבנו ב-Blender'],
  ['pbr', 'PBR', 'צבע מתכתי, קרבון וגומי שמגיבים לאור'],
  ['normal', 'Normal map', 'חספוס באספלט בלי להוסיף מצולעים'],
  ['instancing', 'Instancing', '23,000 עצים בציור אחד לכל אזור'],
  ['clouds', 'Volumetric clouds', 'עננים עם נפח במקום קיר כחול'],
  ['shadows', 'Shadow map', 'צללים שמחברים הכל לקרקע'],
  ['gi', 'Global illumination', 'קירוב: אור מהשמיים והקרקע + הצללה בפינות'],
  ['ssr', 'Screen space reflections', 'הכביש משקף'],
  ['particles', 'Particle system', 'גשם, רסס וניצוצות'],
  ['bloom', 'Bloom', 'זוהר סביב מקורות אור'],
];
const on = Object.fromEntries(LAYERS.map(l => [l[0], true]));
let rain = params.has('rain');
if (params.has('layers')) LAYERS.forEach((l, i) => { on[l[0]] = i < +params.get('layers'); });

// ---------- renderer ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(capture ? 1 : Math.min(devicePixelRatio, 1.5));
renderer.setSize(innerWidth, innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.getElementById('game').appendChild(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(62, innerWidth / innerHeight, 0.3, 2400);

// deterministic random, so every run draws the same world
let seed = 7;
const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;

// ---------- procedural textures ----------
function noiseField(n, cells) {
  const g = Array.from({ length: cells * cells }, rnd);
  const at = (x, y) => g[((y + cells) % cells) * cells + ((x + cells) % cells)];
  return (u, v) => {
    const x = u * cells / n, y = v * cells / n, xi = Math.floor(x), yi = Math.floor(y);
    const fx = x - xi, fy = y - yi, sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
    return (at(xi, yi) * (1 - sx) + at(xi + 1, yi) * sx) * (1 - sy) +
      (at(xi, yi + 1) * (1 - sx) + at(xi + 1, yi + 1) * sx) * sy;
  };
}
function canvasTexture(n, paint, srgb = false) {
  const c = document.createElement('canvas');
  c.width = c.height = n;
  const ctx = c.getContext('2d'), img = ctx.createImageData(n, n);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const [r, g, b] = paint(x, y);
    img.data.set([r, g, b, 255], (y * n + x) * 4);
  }
  ctx.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
const grain = noiseField(256, 96), lumps = noiseField(256, 20), big = noiseField(256, 6);
const height = (x, y) => grain(x, y) * 0.75 + lumps(x, y) * 0.25;
const asphaltMap = canvasTexture(256, (x, y) => {
  const v = 92 + (grain(x, y) - 0.5) * 38 + (big(x, y) - 0.5) * 18;
  return [v, v, v + 3];
}, true);
const asphaltNormal = canvasTexture(256, (x, y) => {
  const dx = height(x + 1, y) - height(x - 1, y), dy = height(x, y + 1) - height(x, y - 1);
  const nx = -dx * 1.6, ny = dy * 1.6, len = Math.hypot(nx, ny, 1);
  return [127 + nx / len * 127, 127 + ny / len * 127, 127 + 127 / len];
});
// green channel is roughness in three.js: dark patches are puddles
const puddles = canvasTexture(256, (x, y) => {
  const v = THREE.MathUtils.smoothstep(big(x, y) * 0.7 + lumps(x, y) * 0.3, 0.40, 0.56) * 255;
  return [v, v, v];
});

// ---------- track ----------
const curve = new THREE.CatmullRomCurve3([
  [0, 0], [0, 170], [40, 260], [140, 290], [230, 240], [235, 150], [170, 90], [190, 10],
  [290, -60], [280, -170], [180, -215], [60, -190], [5, -110],
].map(([x, z]) => new THREE.Vector3(x, 0, z)), true, 'catmullrom', 0.5);
const LEN = curve.getLength();
const HALF = 7;
const up = new THREE.Vector3(0, 1, 0);
function frame(s) {
  const u = ((s / LEN) % 1 + 1) % 1;
  const p = curve.getPointAt(u), t = curve.getTangentAt(u).normalize();
  const side = new THREE.Vector3().crossVectors(up, t).normalize(); // to the left of travel
  return { p, t, side };
}
const samples = [];
for (let i = 0; i < 700; i++) samples.push(curve.getPointAt(i / 700));
const distToTrack = (x, z) => {
  let d = 1e12;
  for (const p of samples) d = Math.min(d, (p.x - x) ** 2 + (p.z - z) ** 2);
  return Math.sqrt(d);
};

function ribbon(from, to, y, segs, uvScale, color) {
  const pos = [], uv = [], col = [], idx = [];
  for (let i = 0; i <= segs; i++) {
    const s = i / segs * LEN, { p, side } = frame(s);
    for (const [k, off] of [from, to].entries()) {
      pos.push(p.x + side.x * off, y, p.z + side.z * off);
      uv.push(k * Math.abs(to - from) / uvScale, s / uvScale);
      if (color) col.push(...color(i, k));
    }
    if (i < segs) { const a = i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  if (color) g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  const n = g.getAttribute('normal');
  if (n.getY(0) < 0) { // flip so the ribbon faces the sky
    for (let i = 0; i < idx.length; i += 3) [idx[i + 1], idx[i + 2]] = [idx[i + 2], idx[i + 1]];
    g.setIndex(idx); g.computeVertexNormals();
  }
  return g;
}

// ---------- materials: a flat (no PBR) and a PBR version of each ----------
const pairs = [];
function surface(flatColor, pbr, extra = {}) {
  const flat = new THREE.MeshLambertMaterial({ color: flatColor, ...extra });
  const real = pbr instanceof THREE.Material ? pbr : new THREE.MeshStandardMaterial({ ...pbr, ...extra });
  const pair = { flat, real, users: [] };
  pairs.push(pair);
  return pair;
}
const use = (mesh, pair) => { pair.users.push(mesh); mesh.material = on.pbr ? pair.real : pair.flat; return mesh; };
function addMesh(geo, pair, { cast = false, receive = true, parent = scene } = {}) {
  const m = new THREE.Mesh(geo);
  m.castShadow = cast; m.receiveShadow = receive;
  parent.add(m);
  return use(m, pair);
}

const roadPair = surface(0x55565a, { map: asphaltMap, normalMap: asphaltNormal, roughness: 0.86, metalness: 0 });
const road = addMesh(ribbon(-HALF, HALF, 0.02, 1400, 4), roadPair);
const linePair = surface(0xdddddd, { color: 0xd8d8d4, roughness: 0.55 });
for (const s of [-1, 1]) addMesh(ribbon(s * (HALF - 0.55), s * (HALF - 0.3), 0.035, 1400, 6), linePair);
const kerbPair = surface(0xffffff, { roughness: 0.6, vertexColors: true }, {});
kerbPair.flat.vertexColors = true;
for (const s of [-1, 1]) {
  const g = ribbon(s * HALF, s * (HALF + 1.1), 0.045, 1400, 6, () => [1, 1, 1]).toNonIndexed();
  const c = g.getAttribute('color');
  for (let v = 0; v < c.count; v++) {
    const red = Math.floor(v / 12) % 2 === 0;
    c.setXYZ(v, red ? 0.55 : 0.82, red ? 0.03 : 0.82, red ? 0.02 : 0.80);
  }
  addMesh(g, kerbPair);
}
const grassTex = canvasTexture(256, (x, y) => {
  const v = (grain(x, y) - 0.5) * 46 + (lumps(x, y) - 0.5) * 30;
  return [66 + v * 0.7, 96 + v, 40 + v * 0.5];
}, true);
grassTex.repeat.set(220, 220);
const grass = addMesh(new THREE.PlaneGeometry(2200, 2200).rotateX(-Math.PI / 2),
  surface(0x4f9a2e, { map: grassTex, roughness: 1 }));
grass.position.set(130, -0.02, 30);

// guard rails
const railPair = surface(0x8a8f96, { color: 0xaab0b8, roughness: 0.38, metalness: 0.85, side: THREE.DoubleSide });
for (const s of [-1, 1]) {
  const off = s * (HALF + 5.5), pos = [], idx = [], n = 700;
  for (let i = 0; i <= n; i++) {
    const { p, side } = frame(i / n * LEN);
    pos.push(p.x + side.x * off, 0.45, p.z + side.z * off, p.x + side.x * off, 1.0, p.z + side.z * off);
    if (i < n) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx); g.computeVertexNormals();
  addMesh(g, railPair, { cast: true });
}

// signs and start gantry (invented names)
function sign(text, bg, fg, w, h, glow) {
  const c = document.createElement('canvas');
  c.width = 512; c.height = Math.round(512 * h / w);
  const x = c.getContext('2d');
  x.fillStyle = bg; x.fillRect(0, 0, c.width, c.height);
  x.fillStyle = fg; x.textAlign = 'center'; x.textBaseline = 'middle';
  x.font = `bold ${c.height * 0.62}px sans-serif`;
  x.fillText(text, c.width / 2, c.height / 2, c.width * 0.92);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({
    map: t, roughness: 0.5, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: glow }));
}
const names = [['VOLTARA', '#0b1f4d', '#ffd23f'], ['KESHET OIL', '#111111', '#ff7a1a'],
  ['NOVAPAY', '#3a0b63', '#ffffff'], ['ZAVA TYRES', '#f2f2f2', '#c1121f']];
for (let i = 0; i < 12; i++) {
  const s = (i + 0.5) / 12 * LEN, { p, t, side } = frame(s), k = i % 2 ? 1 : -1;
  const b = sign(...names[i % 4], 12, 2.6, i % 3 === 0 ? 1.6 : 0.25);
  b.position.copy(p).addScaledVector(side, k * (HALF + 8)).setY(2.6);
  b.lookAt(b.position.clone().addScaledVector(t, -1).addScaledVector(side, -k * 0.8));
  scene.add(b);
}
{
  const { p, t, side } = frame(28);
  const pillar = surface(0x333333, { color: 0x22252b, roughness: 0.4, metalness: 0.7 });
  for (const k of [-1, 1]) {
    const m = addMesh(new THREE.BoxGeometry(0.6, 8, 0.6), pillar, { cast: true });
    m.position.copy(p).addScaledVector(side, k * (HALF + 2)).setY(4);
  }
  const top = sign('ERGO GRAND PRIX', '#14161c', '#ffffff', (HALF + 2) * 2, 2.2, 0.5);
  top.position.copy(p).setY(7.6);
  top.lookAt(top.position.clone().sub(t));
  scene.add(top);
  for (let i = -4; i <= 4; i++) {
    const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.16, 12, 8),
      new THREE.MeshStandardMaterial({ color: 0x220000, emissive: 0xff2010, emissiveIntensity: 6 }));
    lamp.position.copy(p).addScaledVector(side, i * 1.2).setY(6.2);
    scene.add(lamp);
  }
}

// ---------- trees ----------
function treeGeometry(layers, sides) {
  const parts = [];
  const paint = (g, r, gr, b) => {
    const c = new Float32Array(g.getAttribute('position').count * 3);
    for (let i = 0; i < c.length; i += 3) c.set([r, gr, b], i);
    g.setAttribute('color', new THREE.BufferAttribute(c, 3));
    return g;
  };
  parts.push(paint(new THREE.CylinderGeometry(0.18, 0.28, 1.4, 5, 1, true).translate(0, 0.7, 0), 0.10, 0.06, 0.03));
  for (let i = 0; i < layers; i++) {
    parts.push(paint(new THREE.ConeGeometry(1.9 - i * 0.42, 2.6, sides, 1, true).translate(0, 2.2 + i * 1.25, 0),
      0.025 + i * 0.012, 0.11 + i * 0.03, 0.04));
  }
  return mergeGeometries(parts);
}
const treePair = surface(0xffffff, { roughness: 0.95, vertexColors: true, side: THREE.DoubleSide });
treePair.flat.vertexColors = true; treePair.flat.side = THREE.DoubleSide;
const forest = new THREE.Group(), blocks = new THREE.Group();
scene.add(forest, blocks);
{
  const geo = treeGeometry(3, 7), chunks = new Map();
  let placed = 0;
  while (placed < 23000) {
    const near = rnd() < 0.75;
    const { p, side } = frame(rnd() * LEN);
    const off = (rnd() < 0.5 ? -1 : 1) * (HALF + 11 + rnd() * rnd() * (near ? 60 : 320));
    const x = p.x + side.x * off + (rnd() - 0.5) * 10, z = p.z + side.z * off + (rnd() - 0.5) * 10;
    if (distToTrack(x, z) < HALF + 10) continue;
    const key = `${Math.floor(x / 90)},${Math.floor(z / 90)}`;
    if (!chunks.has(key)) chunks.set(key, []);
    const sc = 0.7 + rnd() * 0.9;
    chunks.get(key).push(new THREE.Matrix4().compose(new THREE.Vector3(x, 0, z),
      new THREE.Quaternion().setFromAxisAngle(up, rnd() * 6.3), new THREE.Vector3(sc, sc * (0.8 + rnd() * 0.5), sc)));
    placed++;
  }
  for (const list of chunks.values()) {
    const m = new THREE.InstancedMesh(geo, treePair.real, list.length);
    list.forEach((mat, i) => m.setMatrixAt(i, mat));
    m.computeBoundingSphere();
    m.castShadow = m.receiveShadow = true;
    forest.add(use(m, treePair));
  }
  const boxPair = surface(0x1f6b2a, { color: 0x1d5a26, roughness: 1 });
  const cube = new THREE.BoxGeometry(3, 4, 3);
  for (let i = 0; i < 260; i++) {
    const { p, side } = frame(rnd() * LEN), off = (rnd() < 0.5 ? -1 : 1) * (HALF + 13 + rnd() * 40);
    const x = p.x + side.x * off, z = p.z + side.z * off;
    if (distToTrack(x, z) < HALF + 10) continue;
    const m = addMesh(cube, boxPair, { cast: true, parent: blocks });
    m.position.set(x, 2, z);
  }
}

// ---------- sky, with ray-marched clouds ----------
const sunDir = new THREE.Vector3(-0.45, 0.62, 0.35).normalize();
const skyUniforms = { sunDir: { value: sunDir }, clouds: { value: 1 }, rain: { value: 0 }, time: { value: 0 } };
const skyMaterial = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, uniforms: skyUniforms,
  vertexShader: `varying vec3 dir; void main(){ dir = position;
    vec4 p = projectionMatrix * modelViewMatrix * vec4(position,1.0); gl_Position = p.xyww; }`,
  fragmentShader: `
    uniform vec3 sunDir; uniform float clouds, rain, time; varying vec3 dir;
    float hash(vec3 p){ p = fract(p*0.3183099 + 0.1); p *= 17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
    float noise(vec3 x){ vec3 i = floor(x), f = fract(x); f = f*f*(3.0-2.0*f);
      return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x), mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
                 mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x), mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z); }
    float fbm(vec3 p){ float a = 0.5, s = 0.0; for(int i=0;i<4;i++){ s += a*noise(p); p = p*2.03 + 7.1; a *= 0.5; } return s; }
    float density(vec3 p){
      float h = (p.y - 1.0) / 0.55; if (h < 0.0 || h > 1.0) return 0.0;
      float cover = mix(0.50, 0.28, rain);
      return clamp((fbm(p*1.35 + vec3(time*0.02,0.0,0.0)) - cover) * 3.2, 0.0, 1.0) * smoothstep(0.0,0.2,h) * smoothstep(1.0,0.5,h);
    }
    void main(){
      vec3 d = normalize(dir);
      vec3 sky = mix(vec3(0.56,0.70,0.86), vec3(0.11,0.27,0.58), pow(clamp(d.y,0.0,1.0),0.55));
      sky = mix(sky, mix(vec3(0.34,0.37,0.40), vec3(0.16,0.18,0.22), clamp(d.y*2.0,0.0,1.0)), rain);
      float s = max(dot(d, sunDir), 0.0);
      sky += (vec3(1.0,0.85,0.6)*pow(s,900.0)*14.0 + vec3(1.0,0.7,0.4)*pow(s,12.0)*0.22) * (1.0 - rain);
      if (clouds > 0.5 && d.y > 0.015) {
        float t0 = 1.0/d.y, t1 = 1.55/d.y, step_ = min((t1-t0)/22.0, 0.35), t = t0 + step_*hash(d*311.0);
        vec3 acc = vec3(0.0); float a = 0.0;
        for (int i=0;i<22;i++){
          vec3 p = d*t; float den = density(p);
          if (den > 0.01) {
            float lit = clamp((den - density(p + sunDir*0.14))*1.8 + 0.45, 0.0, 1.0);
            vec3 c = mix(vec3(0.50,0.57,0.70), vec3(1.25,1.16,1.04), lit);
            c = mix(c, mix(vec3(0.16,0.18,0.21), vec3(0.45,0.47,0.50), lit), rain);
            float al = den * step_ * 9.0; al = clamp(al, 0.0, 1.0);
            acc += (1.0-a)*al*c; a += (1.0-a)*al;
            if (a > 0.96) break;
          }
          t += step_;
        }
        float fade = smoothstep(0.015, 0.14, d.y);
        sky = mix(sky, acc + sky*(1.0-a), fade);
      }
      gl_FragColor = vec4(sky, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(1000, 48, 24), skyMaterial);
sky.frustumCulled = false;
scene.add(sky);

// ---------- lights ----------
const sun = new THREE.DirectionalLight(0xfff1de, 3.0);
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -45, right: 45, top: 45, bottom: -45, near: 1, far: 220 });
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.04;
scene.add(sun, sun.target);
const hemi = new THREE.HemisphereLight(0xbcd7ff, 0x5a6b3a, 0.35);
const ambient = new THREE.AmbientLight(0xffffff, 0.75);
scene.add(hemi, ambient);
const pmrem = new THREE.PMREMGenerator(renderer);
const envScene = new THREE.Scene();
envScene.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), skyMaterial));
envScene.add(new THREE.Mesh(new THREE.CircleGeometry(49, 24).rotateX(-Math.PI / 2).translate(0, -3, 0),
  new THREE.MeshBasicMaterial({ color: 0x3a4228 })));
let envTarget = null;
function bakeEnvironment() {
  envTarget?.dispose();
  envTarget = pmrem.fromScene(envScene, 0.02);
}

// ---------- cars ----------
const carPaints = [[0x1238b0, 0xff6a10], [0x8a0710, 0xf0f0f0], [0x0c3b2a, 0xd9b300], [0x111114, 0x10b4c8], [0xc9ccd2, 0x8a0710], [0xb05a00, 0x111111]];
const flatColors = { paint: 0, accent: 1 };
let carTemplate = null;
function paintPair(name, i) {
  const [main, acc] = carPaints[i];
  const make = (color, metal, rough, coat = 0, extra = {}) => surface(color,
    new THREE.MeshPhysicalMaterial({ color, metalness: metal, roughness: rough, clearcoat: coat, clearcoatRoughness: 0.08, ...extra }));
  if (name === 'paint') return make(main, 0.6, 0.30, 1);
  if (name === 'accent') return make(acc, 0.45, 0.32, 1);
  if (name === 'carbon') return make(0x0b0b0d, 0.5, 0.40, 0.4);
  if (name === 'rubber') return make(0x0a0a0a, 0, 0.93);
  if (name === 'metal') return make(0x9a9ca2, 1, 0.24);
  if (name === 'white') return make(0xd8d8d8, 0.1, 0.25, 1);
  return make(0x550000, 0, 0.4, 0, { emissive: new THREE.Color(0xff1808), emissiveIntensity: 5 });
}
function boxCar(i) {
  const g = new THREE.Group();
  const part = (w, h, l, x, y, z, c) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, l), new THREE.MeshLambertMaterial({ color: c }));
    m.position.set(x, y, z); m.castShadow = true; g.add(m); return m;
  };
  const [main, acc] = carPaints[i];
  part(0.9, 0.45, 4.6, 0, 0.45, 0, main);
  part(1.9, 0.14, 0.5, 0, 0.3, 2.5, acc);
  part(1.5, 0.14, 0.55, 0, 1.0, -2.3, 0x8a5a2b);
  part(0.35, 0.4, 0.35, 0, 0.9, -0.1, 0x8a5a2b);
  for (const x of [-0.85, 0.85]) for (const z of [1.7, -1.6]) part(0.4, 0.7, 0.7, x, 0.36, z, 0x111111);
  return g;
}
const cars = [];
for (let i = 0; i < 6; i++) {
  const root = new THREE.Group();
  const simple = boxCar(i);
  root.add(simple);
  scene.add(root);
  cars.push({
    root, simple, model: null, wheels: [],
    s: i === 0 ? 0 : 7 + i * 7, d: i === 0 ? -2.5 : (i % 2 ? 2.8 : -2.8),
    v: i === 0 ? 50 : 46 + i * 0.6, lane: i % 2 ? 2.8 : -2.8, steer: 0,
  });
}
new GLTFLoader().load('./models/car.glb', gltf => {
  carTemplate = gltf.scene;
  cars.forEach((car, i) => {
    const model = carTemplate.clone(true), cache = {};
    model.traverse(o => {
      if (o.isMesh) {
        const name = o.material.name;
        cache[name] ??= paintPair(name, i);
        o.castShadow = o.receiveShadow = true;
        use(o, cache[name]);
      }
      if (/^wheel_[FR][LR]$/.test(o.name)) car.wheels.push(o);
    });
    car.model = model;
    car.root.add(model);
  });
  apply();
  window.__ready = true;
});

// ---------- particles ----------
const RAIN = 4500;
const rainGeo = new THREE.BufferGeometry();
const rainPos = new Float32Array(RAIN * 6), rainSeed = new Float32Array(RAIN * 3);
for (let i = 0; i < RAIN * 3; i++) rainSeed[i] = rnd();
rainGeo.setAttribute('position', new THREE.BufferAttribute(rainPos, 3));
const rainLines = new THREE.LineSegments(rainGeo, new THREE.LineBasicMaterial({ color: 0xbfd0e6, transparent: true, opacity: 0.24 }));
rainLines.frustumCulled = false;
scene.add(rainLines);
function puffTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 2, 32, 32, 31);
  g.addColorStop(0, 'rgba(255,255,255,0.9)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64);
  return new THREE.CanvasTexture(c);
}
function pool(n, material) {
  const g = new THREE.BufferGeometry(), pos = new Float32Array(n * 3).fill(-99);
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const points = new THREE.Points(g, material);
  points.frustumCulled = false; scene.add(points);
  const items = Array.from({ length: n }, () => ({ life: 0, v: new THREE.Vector3() }));
  let next = 0;
  return {
    points,
    emit(p, v, life) { const it = items[next]; it.life = life; it.v.copy(v); pos.set([p.x, p.y, p.z], next * 3); next = (next + 1) % n; },
    step(dt, gravity) {
      items.forEach((it, i) => {
        if (it.life <= 0) return;
        it.life -= dt; it.v.y -= gravity * dt;
        if (it.life <= 0) { pos[i * 3 + 1] = -99; return; }
        pos[i * 3] += it.v.x * dt; pos[i * 3 + 1] = Math.max(0.05, pos[i * 3 + 1] + it.v.y * dt); pos[i * 3 + 2] += it.v.z * dt;
      });
      g.attributes.position.needsUpdate = true;
    },
  };
}
const spray = pool(1400, new THREE.PointsMaterial({ map: puffTexture(), size: 1.1, transparent: true, opacity: 0.08, depthWrite: false, color: 0xcfd8e6 }));
const sparks = pool(320, new THREE.PointsMaterial({ size: 0.045, color: new THREE.Color(5, 2.2, 0.4), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));

// ---------- post processing ----------
let composer = null, ssrPass = null, gtaoPass = null, bloomPass = null;
function buildComposer() {
  composer?.dispose();
  const w = innerWidth, h = innerHeight;
  composer = new EffectComposer(renderer);
  ssrPass = gtaoPass = bloomPass = null;
  if (on.ssr) {
    ssrPass = new SSRPass({ renderer, scene, camera, width: w, height: h, selects: [road], groundReflector: null });
    ssrPass.thickness = 0.35;
    ssrPass.maxDistance = 45;
    ssrPass.blur = true;
    ssrPass.distanceAttenuation = true;
    ssrPass.fresnel = true;
    ssrPass.opacity = rain ? 0.85 : 0.16;
    composer.addPass(ssrPass);
  } else composer.addPass(new RenderPass(scene, camera));
  if (on.gi) {
    gtaoPass = new GTAOPass(scene, camera, w, h);
    gtaoPass.updateGtaoMaterial({ radius: 0.9, distanceExponent: 1.4, thickness: 1.2, scale: 1.1, samples: 12 });
    gtaoPass.blendIntensity = 0.9;
    composer.addPass(gtaoPass);
  }
  if (on.bloom) {
    bloomPass = new UnrealBloomPass(new THREE.Vector2(w, h), 0.42, 0.55, 0.92);
    composer.addPass(bloomPass);
  }
  composer.addPass(new OutputPass());
}

// ---------- apply the toggles ----------
function apply() {
  for (const pair of pairs) for (const m of pair.users) m.material = on.pbr ? pair.real : pair.flat;
  const wet = rain ? 1 : 0;
  const r = roadPair.real;
  r.normalMap = on.normal ? asphaltNormal : null;
  r.normalScale.setScalar(rain ? 0.15 : 0.45);
  r.roughnessMap = rain ? puddles : null;
  r.roughness = rain ? 0.55 : 0.86;
  r.color.setScalar(rain ? 0.45 : 1);
  r.needsUpdate = true;
  roadPair.flat.color.set(rain ? 0x34363b : 0x55565a);
  for (const car of cars) {
    if (car.model) car.model.visible = on.blender;
    car.simple.visible = !on.blender || !car.model;
  }
  forest.visible = on.instancing;
  blocks.visible = !on.instancing;
  skyUniforms.clouds.value = on.clouds ? 1 : 0;
  skyUniforms.rain.value = wet;
  sun.castShadow = on.shadows;
  sun.intensity = rain ? 0.9 : 3.4;
  bakeEnvironment();
  scene.environment = on.gi ? envTarget.texture : null;
  scene.environmentIntensity = rain ? 0.85 : 0.65;
  hemi.visible = on.gi;
  ambient.intensity = on.gi ? 0.08 : (rain ? 0.55 : 0.8);
  scene.fog = new THREE.Fog(rain ? 0x6d747d : 0x9fb8d6, rain ? 40 : 180, rain ? 330 : 900);
  rainLines.visible = rain && on.particles;
  spray.points.visible = sparks.points.visible = on.particles;
  buildComposer();
  buttons.forEach((b, i) => b.setAttribute('aria-pressed', String(on[LAYERS[i][0]])));
  rainButton.setAttribute('aria-pressed', String(rain));
}

// ---------- ui ----------
const panel = document.getElementById('layers');
const buttons = LAYERS.map(([key, name, hint], i) => {
  const b = document.createElement('button');
  b.type = 'button';
  b.innerHTML = `<i>${i + 1}</i><span><b dir="ltr">${name}</b><small>${hint}</small></span>`;
  b.onclick = () => { stopShow(); on[key] = !on[key]; apply(); toast(name); };
  panel.appendChild(b);
  return b;
});
const rainButton = document.getElementById('rain');
rainButton.onclick = () => { stopShow(); rain = !rain; apply(); };
document.getElementById('all').onclick = () => { stopShow(); LAYERS.forEach(l => on[l[0]] = true); apply(); };
document.getElementById('none').onclick = () => { stopShow(); LAYERS.forEach(l => on[l[0]] = false); apply(); };
document.getElementById('show').onclick = () => startShow();
document.getElementById('menu').onclick = () => document.body.classList.toggle('open');
const title = document.getElementById('title');
let titleUntil = 0, clock = 0;
function toast(text, sub = '') {
  title.querySelector('b').textContent = text;
  title.querySelector('small').textContent = sub;
  title.hidden = false;
  titleUntil = clock + 2.4;
}

// ---------- the show: the same race, one word at a time ----------
let show = null;
const SHOW = [[0, 'before'], [2.2, 0], [4.4, 1], [6.6, 2], [8.8, 3], [11.6, 4], [14, 5], [16.2, 6], [19, 'rain'], [21, 7], [23.8, 8], [26.6, 9], [30.5, 'end']];
function startShow() {
  stopShow();
  document.body.classList.remove('open');
  rain = false;
  LAYERS.forEach(l => on[l[0]] = false);
  apply();
  show = { t: 0, i: 0 };
}
function stopShow() { show = null; }
function stepShow(dt) {
  if (!show) return;
  show.t += dt;
  while (show.i < SHOW.length && show.t >= SHOW[show.i][0]) {
    const what = SHOW[show.i++][1];
    if (what === 'before') toast('לפני', 'בלי אף אחת מהמילים');
    else if (what === 'rain') { rain = true; apply(); toast('ועכשיו גשם'); }
    else if (what === 'end') { toast('אותו מרוץ', '10 מילים'); show = null; return; }
    else { on[LAYERS[what][0]] = true; apply(); toast(LAYERS[what][1], `${what + 1}/10`); }
  }
}

// ---------- driving ----------
const keys = {};
let manualUntil = 0;
const map = { ArrowLeft: 'left', ArrowRight: 'right', ArrowUp: 'gas', ArrowDown: 'brake', KeyA: 'left', KeyD: 'right', KeyW: 'gas', KeyS: 'brake' };
addEventListener('keydown', e => { if (map[e.code]) { keys[map[e.code]] = true; e.preventDefault(); } });
addEventListener('keyup', e => { if (map[e.code]) keys[map[e.code]] = false; });
for (const el of document.querySelectorAll('[data-key]')) {
  const set = v => e => { e.preventDefault(); keys[el.dataset.key] = v; };
  el.addEventListener('pointerdown', set(true));
  for (const n of ['pointerup', 'pointerleave', 'pointercancel']) el.addEventListener(n, set(false));
}

const tmpP = new THREE.Vector3(), tmpV = new THREE.Vector3(), camPos = new THREE.Vector3(), camLook = new THREE.Vector3();
let camReady = false;
function curvatureAt(s) {
  const a = frame(s).t, b = frame(s + 14).t;
  return Math.atan2(a.z * b.x - a.x * b.z, a.x * b.x + a.z * b.z) / 14; // positive: turning left
}
function update(dt) {
  clock += dt;
  if (Object.values(keys).some(Boolean)) manualUntil = clock + 3;
  const me = cars[0], manual = clock < manualUntil;
  cars.forEach((car, i) => {
    const k = curvatureAt(car.s);
    let steer = 0, target;
    if (i === 0 && manual) {
      steer = (keys.left ? 1 : 0) - (keys.right ? 1 : 0);
      target = keys.gas ? 85 : keys.brake ? 15 : 50;
      car.d += (steer * 9 - k * car.v * car.v * 0.12) * dt;
      if (Math.abs(car.d) > HALF - 1) target = Math.min(target, 30); // kerbs and grass slow you down
      car.d = THREE.MathUtils.clamp(car.d, -HALF - 3, HALF + 3);
    } else {
      // racing line: aim inside the corner, keep out of the car ahead
      let want = THREE.MathUtils.clamp(k * 260, -4, 4) + car.lane * 0.35;
      for (const other of cars) {
        if (other === car) continue;
        const gap = ((other.s - car.s) % LEN + LEN * 1.5) % LEN - LEN / 2;
        if (gap > -3 && gap < 16 && Math.abs(other.d - car.d) < 2.6) want = other.d + (other.d > 0 ? -3.4 : 3.4);
      }
      const move = THREE.MathUtils.clamp(want - car.d, -5 * dt, 5 * dt);
      car.d += move;
      steer = THREE.MathUtils.clamp(move / dt / 5, -1, 1);
      target = THREE.MathUtils.clamp(62 - Math.abs(k) * 1300, 34, 62) + (i === 0 ? 3 : i * 0.3);
    }
    car.v += THREE.MathUtils.clamp(target - car.v, -30 * dt, 14 * dt);
    if (rain) car.v = Math.min(car.v, 60);
    car.s += car.v * dt;
    car.steer += (steer - car.steer) * Math.min(1, dt * 8);
    const { p, t, side } = frame(car.s);
    car.root.position.copy(p).addScaledVector(side, car.d).setY(0.01);
    car.root.rotation.set(0, Math.atan2(t.x, t.z) + car.steer * 0.07, car.steer * 0.012);
    car.wheels.forEach(w => {
      w.rotation.order = 'YXZ';
      w.rotation.x += car.v * dt / 0.35;
      w.rotation.y = /F/.test(w.name) ? car.steer * 0.22 + k * 3 : 0;
    });
    if (on.particles) {
      const rel = ((car.s - me.s) % LEN + LEN * 1.5) % LEN - LEN / 2;
      if (rel > -30 && rel < 90) {
        if (rain) for (let n = 0; n < 3; n++) {
          tmpP.copy(car.root.position).addScaledVector(t, -2.4).addScaledVector(side, (n % 2 ? 0.8 : -0.8));
          tmpP.y = 0.25;
          tmpV.copy(t).multiplyScalar(car.v * 0.55).addScaledVector(side, (rnd() - 0.5) * 7);
          tmpV.y = 1.5 + rnd() * 3.5;
          spray.emit(tmpP, tmpV, 0.45 + rnd() * 0.3);
        }
        if (car.v > 52 && Math.abs(k) > 0.006 && rnd() < dt * 5) for (let n = 0; n < 8; n++) {
          tmpP.copy(car.root.position).addScaledVector(t, -2.0); tmpP.y = 0.1;
          tmpV.copy(t).multiplyScalar(car.v * 0.7 + (rnd() - 0.5) * 10).addScaledVector(side, (rnd() - 0.5) * 7);
          tmpV.y = 0.8 + rnd() * 3;
          sparks.emit(tmpP, tmpV, 0.2 + rnd() * 0.3);
        }
      }
    }
  });
  spray.step(dt, 7);
  sparks.step(dt, 14);

  // chase camera
  const { t } = frame(me.s);
  const want = tmpP.copy(me.root.position).addScaledVector(t, -7.0).setY(2.7);
  if (!camReady) { camPos.copy(want); camReady = true; } else camPos.lerp(want, 1 - Math.exp(-dt * 9));
  camera.position.copy(camPos);
  camLook.copy(me.root.position).addScaledVector(t, 7).setY(0.9);
  camera.lookAt(camLook);
  sky.position.copy(camera.position);
  sun.position.copy(me.root.position).addScaledVector(sunDir, 90);
  sun.target.position.copy(me.root.position);
  skyUniforms.time.value = clock;

  if (rainLines.visible) {
    const fwd = tmpV.copy(t);
    for (let i = 0; i < RAIN; i++) {
      const fall = (rainSeed[i * 3 + 1] - clock * 1.6) % 1, y = (fall < 0 ? fall + 1 : fall) * 14;
      const x = camera.position.x + (rainSeed[i * 3] - 0.5) * 46 + fwd.x * 14;
      const z = camera.position.z + (rainSeed[i * 3 + 2] - 0.5) * 46 + fwd.z * 14;
      rainPos.set([x, y, z, x - fwd.x * 0.28, y + 0.75, z - fwd.z * 0.28], i * 6);
    }
    rainGeo.attributes.position.needsUpdate = true;
  }

  const place = 1 + cars.slice(1).filter(c => ((c.s - me.s) > 0)).length;
  document.getElementById('pos').textContent = `P${place}`;
  document.getElementById('speed').textContent = `${Math.round(me.v * 3.6)} km/h`;
  if (!title.hidden && clock > titleUntil) title.hidden = true;
  stepShow(dt);
}

function resize() {
  camera.aspect = innerWidth / innerHeight;
  camera.fov = camera.aspect < 0.8 ? 72 : 58;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
  buildComposer();
}
addEventListener('resize', resize);
resize();
apply();
if (params.has('demo')) startShow();

let last = performance.now();
if (capture) {
  window.__step = (dt, draw = true) => { update(dt); if (draw) composer.render(); };
  window.__jump = s => { cars.forEach((c, i) => c.s = s + (i ? 7 + i * 7 : 0)); camReady = false; };
  window.__stats = () => ({ calls: renderer.info.render.calls, tris: renderer.info.render.triangles });
} else {
  renderer.setAnimationLoop(now => {
    const dt = Math.min(0.05, Math.max(0.001, (now - last) / 1000));
    last = now;
    update(dt);
    composer.render();
  });
}
