// Cuadrano Estudio · hero3d.js
// The hero scene: a glass "cuadrado" (the Cuadrano square) with a warm core, orbited by CC0 / own-work GLBs that
// stand for the sectors we serve (dental, wine, food, vets). Patterns follow demos-leads-20261201/site2/common.js:
// capped DPR, RoomEnvironment reflections (no HDRI download), GLB loader with a procedural fallback, fitModel,
// and a render loop that pauses when off-screen or when the tab is hidden. GPU-light on purpose.
import * as THREE from './vendor/three.module.min.js';
import { GLTFLoader } from './vendor/GLTFLoader.js';
import { RoomEnvironment } from './vendor/RoomEnvironment.js';

const BASE = new URL('.', import.meta.url).href;
const MODELS = ['tooth', 'wine_glass', 'lemon', 'pet_ball'];

function fitModel(obj, size) {
  const box = new THREE.Box3().setFromObject(obj), dim = box.getSize(new THREE.Vector3()), c = box.getCenter(new THREE.Vector3());
  const k = size / Math.max(dim.x, dim.y, dim.z || 1e-6);
  obj.scale.multiplyScalar(k);
  obj.position.sub(c.multiplyScalar(k));
  const pivot = new THREE.Group(); pivot.add(obj); return pivot;
}

function roundedBox(w, r, seg = 5) {
  // RoundedBox without the addon: subdivided box, vertices pushed toward a rounded shape
  const g = new THREE.BoxGeometry(w, w, w, seg * 2, seg * 2, seg * 2), p = g.attributes.position, v = new THREE.Vector3(), h = w / 2 - r;
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    const inner = new THREE.Vector3(Math.max(-h, Math.min(h, v.x)), Math.max(-h, Math.min(h, v.y)), Math.max(-h, Math.min(h, v.z)));
    const d = v.clone().sub(inner); if (d.lengthSq() > 0) d.setLength(r);
    p.setXYZ(i, inner.x + d.x, inner.y + d.y, inner.z + d.z);
  }
  g.computeVertexNormals(); return g;
}

export async function mountHero(stage, { mobile = false, poster = false } = {}) {
  const canvas = document.createElement('canvas');
  canvas.setAttribute('aria-hidden', 'true');
  stage.appendChild(canvas);
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: !mobile, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: poster });
  } catch (e) { canvas.remove(); return; }
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, poster ? 2 : mobile ? 1.25 : 1.5));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.setClearColor(0x0b0c0e, 1);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0b0c0e);
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.85;
  pm.dispose();

  const camera = new THREE.PerspectiveCamera(mobile ? 42 : 34, 16 / 9, 0.1, 100);
  camera.position.set(0, 0.35, mobile ? 9.4 : 8.6);

  const key = new THREE.DirectionalLight(0xffe2bd, 2.4); key.position.set(4, 5, 6);
  const rim = new THREE.DirectionalLight(0xefe6d8, 1.6); rim.position.set(-6, 2, -4);
  const fill = new THREE.PointLight(0xf0b46b, 18, 12, 1.6); fill.position.set(0, 0, 0);
  scene.add(key, rim, new THREE.HemisphereLight(0x2a2f38, 0x0b0c0e, 0.6));

  // everything lives in a rig we can shift right (desktop: text sits on the left) or up (phones: text below)
  const rig = new THREE.Group(); scene.add(rig);
  const world = new THREE.Group(); rig.add(world);

  // --- the glass square + warm core
  const glass = new THREE.Mesh(roundedBox(1.7, 0.26, mobile ? 3 : 5), new THREE.MeshPhysicalMaterial({
    color: 0xffffff, metalness: 0, roughness: 0.06, transmission: 1, thickness: 1.1, ior: 1.5,
    attenuationColor: new THREE.Color(0xf6d2a2), attenuationDistance: 3.2, clearcoat: 1, clearcoatRoughness: 0.05,
    iridescence: 0.35, iridescenceIOR: 1.3, specularIntensity: 1, envMapIntensity: 1.2,
  }));
  world.add(glass);
  const core = new THREE.Mesh(roundedBox(0.46, 0.08, 2), new THREE.MeshStandardMaterial({ color: 0xf0b46b, emissive: 0xe48f4a, emissiveIntensity: 1.15, roughness: 0.35, metalness: 0.1 }));
  core.position.set(0, 0, 0);
  glass.add(core, fill);
  // thin frame lines around the glass, like a blueprint
  const edges = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(2.05, 2.05, 2.05)), new THREE.LineBasicMaterial({ color: 0xf2eee7, transparent: true, opacity: 0.12 }));
  world.add(edges);

  // --- orbit ring + sector objects
  const R = 2.35, tilt = new THREE.Euler(0.42, 0, -0.18);
  const orbit = new THREE.Group(); orbit.rotation.copy(tilt); world.add(orbit);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(R, 0.006, 6, 220), new THREE.MeshBasicMaterial({ color: 0xf2eee7, transparent: true, opacity: 0.16 }));
  ring.rotation.x = Math.PI / 2; orbit.add(ring);
  const ring2 = new THREE.Mesh(new THREE.TorusGeometry(R * 1.32, 0.004, 6, 220), new THREE.MeshBasicMaterial({ color: 0xe8925a, transparent: true, opacity: 0.12 }));
  ring2.rotation.set(Math.PI / 2 + 0.5, 0.3, 0); world.add(ring2);

  const loader = new GLTFLoader();
  const sats = [];
  const fallbackMat = new THREE.MeshPhysicalMaterial({ color: 0xf2eee7, roughness: 0.25, clearcoat: 1 });
  const loaded = MODELS.map((id, i) => new Promise((res) => {
    loader.load(`${BASE}models/${id}.glb?v=b8efbffa`, (g) => res(g.scene), undefined, () => res(new THREE.Mesh(new THREE.IcosahedronGeometry(0.4, 3), fallbackMat)));
  }).then((obj) => {
    const size = { tooth: 0.78, wine_glass: 0.95, lemon: 0.62, pet_ball: 0.5 }[id] ?? 0.6;
    const piv = fitModel(obj, size);
    piv.userData = { a: (i / MODELS.length) * Math.PI * 2 + 0.4, spin: 0.25 + i * 0.07, bob: i * 1.7 };
    piv.scale.setScalar(0.001);
    orbit.add(piv); sats.push(piv);
  }));

  // --- soft warm/teal glow behind the glass (gives the transmission something to refract)
  const gc = document.createElement('canvas'); gc.width = gc.height = 256;
  const gx = gc.getContext('2d');
  const grad = gx.createRadialGradient(128, 128, 0, 128, 128, 128);
  grad.addColorStop(0, 'rgba(240,180,107,0.55)'); grad.addColorStop(0.35, 'rgba(228,143,74,0.22)'); grad.addColorStop(0.7, 'rgba(239,230,216,0.05)'); grad.addColorStop(1, 'rgba(0,0,0,0)');
  gx.fillStyle = grad; gx.fillRect(0, 0, 256, 256);
  const glowTex = new THREE.CanvasTexture(gc); glowTex.colorSpace = THREE.SRGBColorSpace;
  const glow = new THREE.Mesh(new THREE.PlaneGeometry(11, 11), new THREE.MeshBasicMaterial({ map: glowTex, transparent: true, depthWrite: false, toneMapped: false }));
  glow.position.z = -3.2; rig.add(glow);

  // --- dust: a soft shell of points
  const N = mobile ? 380 : 900, pos = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) {
    const r = 3.2 + Math.random() * 4.5, th = Math.random() * Math.PI * 2, ph = Math.acos(2 * Math.random() - 1);
    pos.set([r * Math.sin(ph) * Math.cos(th), r * Math.cos(ph) * 0.6, r * Math.sin(ph) * Math.sin(th)], i * 3);
  }
  const dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const dust = new THREE.Points(dg, new THREE.PointsMaterial({ color: 0xf0c48a, size: mobile ? 0.035 : 0.028, transparent: true, opacity: 0.55, depthWrite: false }));
  world.add(dust);

  // --- layout, input, loop
  const pointer = { x: 0, y: 0, tx: 0, ty: 0 };
  addEventListener('pointermove', (e) => { pointer.tx = (e.clientX / innerWidth) * 2 - 1; pointer.ty = (e.clientY / innerHeight) * 2 - 1; }, { passive: true });
  const layout = () => {
    const w = stage.clientWidth, h = stage.clientHeight;
    renderer.setSize(w, h, false);
    camera.aspect = w / h; camera.updateProjectionMatrix();
    const narrow = w / h < 0.9;
    rig.position.set(narrow ? 0.15 : Math.min(3.0, 1.45 + (w / h - 1) * 1.7), narrow ? 2.15 : 0.1, 0);
    rig.scale.setScalar(narrow ? 0.6 : 0.82);
  };
  layout();
  addEventListener('resize', layout);

  let visible = true, raf = 0, last = performance.now(), t = 0, acc = 0, born = 0;
  const minDt = mobile ? 1 / 30 : 0;
  new IntersectionObserver((e) => { visible = e[0].isIntersecting; if (visible) kick(); }).observe(stage);
  document.addEventListener('visibilitychange', () => kick());
  function kick() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  function frame(now) {
    raf = 0;
    if (!visible || document.hidden) return;
    raf = requestAnimationFrame(frame);
    const dt = Math.min(0.05, (now - last) / 1000); last = now; acc += dt;
    if (acc < minDt) return;
    const step = acc; acc = 0; t += step; born = Math.min(1, born + step * 0.9);
    pointer.x += (pointer.tx - pointer.x) * 0.04; pointer.y += (pointer.ty - pointer.y) * 0.04;
    const sc = Math.min(1, scrollY / Math.max(1, stage.clientHeight));
    glass.rotation.set(0.5 + t * 0.12 + pointer.y * 0.25, 0.7 + t * 0.18 + pointer.x * 0.4, 0.1);
    edges.rotation.set(-t * 0.05, t * 0.07, 0);
    core.rotation.set(t * 0.4, t * 0.55, 0);
    orbit.rotation.y = t * 0.16;
    ring2.rotation.z = -t * 0.05;
    dust.rotation.y = t * 0.02;
    for (const s of sats) {
      const u = s.userData, a = u.a;
      s.position.set(Math.cos(a) * R, Math.sin(t * 0.9 + u.bob) * 0.12, Math.sin(a) * R);
      s.rotation.set(Math.sin(t * 0.5 + u.bob) * 0.35, t * u.spin, 0);
      s.scale.setScalar(Math.max(0.001, 1 - (1 - Math.min(1, born * 1.4)) ** 3));
    }
    world.rotation.set(0.08 + pointer.y * 0.08, pointer.x * 0.18, 0);
    world.position.y = sc * 1.2;
    camera.position.z = (mobile ? 9.4 : 8.6) + sc * 2.2;
    renderer.render(scene, camera);
  }

  await Promise.all(loaded);
  if (poster) { born = 1; t = 2.2; }
  kick();
  requestAnimationFrame(() => stage.classList.add('live'));
  if (poster) {
    // offline helper for tools/poster.mjs: freeze a nice frame and expose it as a data URL
    await new Promise((r) => setTimeout(r, 900));
    visible = false;
    pointer.x = pointer.y = pointer.tx = pointer.ty = 0;
    t = 2.2; born = 1; acc = 1; visible = true; frame(performance.now()); visible = false;
    window.__poster = canvas.toDataURL('image/png');
  }
}
