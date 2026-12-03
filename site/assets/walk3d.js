// Cuadrano Estudio · walk3d.js: first-person walkthrough for the generic 3D concepts on recorridos-3d.html.
// Loaded only when the visitor presses "Entrar" (see site.js). three.js r170 (vendored, MIT) + meshopt decoder.
// Scenes: assets/walk/<id>.glb (meshopt + WebP) + <id>.json (walk areas, blockers, viewpoints, light).
// Rendering is on demand: nothing is drawn while the camera is still; the shadow map is rendered once.
import * as THREE from './vendor/three.module.min.js';
import { GLTFLoader } from './vendor/GLTFLoader.js';
import { MeshoptDecoder } from './vendor/meshopt_decoder.module.js';
import { RoomEnvironment } from './vendor/RoomEnvironment.js';

const BASE = new URL('.', import.meta.url).href;
const T = {
  es: { help: 'Arrastra para mirar · camina con el joystick o tocando el suelo', helpK: 'Arrastra para mirar · WASD o flechas para caminar · clic en el suelo para ir', fwd: 'Avanzar', back: 'Retroceder', left: 'Girar a la izquierda', right: 'Girar a la derecha', day: 'Día', night: 'Noche', full: 'Pantalla completa', exit: 'Salir del recorrido', views: 'Puntos de vista', map: 'Plano: toca para ir a ese punto', loading: 'Cargando el modelo…' },
  en: { help: 'Drag to look around · walk with the joystick or tap the floor', helpK: 'Drag to look around · WASD or arrow keys to walk · click the floor to go there', fwd: 'Forward', back: 'Back', left: 'Turn left', right: 'Turn right', day: 'Day', night: 'Night', full: 'Full screen', exit: 'Exit the walkthrough', views: 'Viewpoints', map: 'Floor plan: tap to go to this spot', loading: 'Loading the model…' },
  ca: { help: 'Arrossega per mirar · camina amb el joystick o tocant el terra', helpK: 'Arrossega per mirar · WASD o fletxes per caminar · clic al terra per anar-hi', fwd: 'Avançar', back: 'Retrocedir', left: 'Girar a l\'esquerra', right: 'Girar a la dreta', day: 'Dia', night: 'Nit', full: 'Pantalla completa', exit: 'Sortir del recorregut', views: 'Punts de vista', map: 'Plànol: toca per anar a aquest punt', loading: 'Carregant el model…' },
};

function skyDome(top, bottom) {
  const g = new THREE.SphereGeometry(1, 32, 16);
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: new THREE.Color(top) }, bottom: { value: new THREE.Color(bottom) } },
    vertexShader: 'varying vec3 vP; void main(){ vP = position; vec4 p = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * p; gl_Position.z = gl_Position.w; }',
    fragmentShader: 'uniform vec3 top; uniform vec3 bottom; varying vec3 vP; void main(){ float h = clamp(normalize(vP).y * 1.6 + 0.08, 0.0, 1.0); gl_FragColor = vec4(mix(bottom, top, pow(h, 0.7)), 1.0); }',
  });
  const s = new THREE.Mesh(g, m); s.frustumCulled = false; s.renderOrder = -1;
  return s;
}

export async function mountWalk(host, { id, lang = 'es', mobile = false, onProgress } = {}) {
  const L = T[lang] || T.es;
  const meta = await (await fetch(`${BASE}walk/${id}.json?v=a11cd1ca`)).json();
  const canvas = document.createElement('canvas');
  canvas.className = 'walk-canvas'; canvas.tabIndex = 0;
  canvas.setAttribute('aria-label', L.helpK);
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: !mobile, powerPreference: 'high-performance', preserveDrawingBuffer: !!host.dataset.shot });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, mobile ? 1.25 : 1.5));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.AgXToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.shadowMap.autoUpdate = false;

  const scene = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(renderer);
  const roomEnv = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environment = roomEnv; scene.environmentIntensity = 0.35;
  const sky = skyDome(meta.sky.day[0], meta.sky.day[1]); sky.scale.setScalar(meta.far * 0.9); scene.add(sky);
  const HAZE = 0xc5cdd4; // horizon colour of the HDRI sky, so far hills melt into it
  scene.fog = new THREE.Fog(HAZE, meta.fog[1], meta.fog[2]);
  // day sky: CC0 HDRI (Poly Haven, tone-mapped to a 2048 px JPEG) as background + image-based light, rotated so its
  // sun sits where the scene's sun light comes from
  let skyTex = null, skyEnv = null;
  try {
    skyTex = await new THREE.TextureLoader().loadAsync(`${BASE}walk/sky-day.jpg?v=a11cd1ca`);
    skyTex.mapping = THREE.EquirectangularReflectionMapping; skyTex.colorSpace = THREE.SRGBColorSpace;
    skyEnv = pm.fromEquirectangular(skyTex).texture;
    const d0 = meta.sun.dir, phiD = Math.atan2(d0[2], d0[0]), phiS = (0.5951 - 0.5) * 2 * Math.PI;
    scene.backgroundRotation.set(0, phiD - phiS, 0); scene.environmentRotation.set(0, phiD - phiS, 0);
  } catch (e) { console.warn('[walk3d] sky', e); }
  const camera = new THREE.PerspectiveCamera(mobile ? 70 : 62, 1, 0.05, meta.far);
  camera.rotation.order = 'YXZ';

  const hemi = new THREE.HemisphereLight(meta.hemi.day[0], meta.hemi.day[1], meta.hemi.day[2]); scene.add(hemi);
  const sun = new THREE.DirectionalLight(meta.sun.color, meta.sun.day);
  const c = new THREE.Vector3(...meta.shadow.center), d = new THREE.Vector3(...meta.sun.dir).normalize();
  sun.position.copy(c).addScaledVector(d, 60); sun.target.position.copy(c); scene.add(sun, sun.target);
  sun.castShadow = true; const S = meta.shadow.size / 2, sc = sun.shadow.camera;
  sc.left = -S; sc.right = S; sc.top = S; sc.bottom = -S; sc.near = 1; sc.far = 140;
  sun.shadow.mapSize.setScalar(mobile ? 1024 : 2048); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03; sun.shadow.radius = 3;
  const points = meta.points.map((p) => { const l = new THREE.PointLight(p.c, p.i, p.d, 2); l.position.set(...p.p); scene.add(l); return { l, p }; });

  // ---- model
  const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
  const gltf = await new Promise((res, rej) => loader.load(`${BASE}walk/${id}.glb?v=a11cd1ca`, res, (e) => e.total && onProgress?.(e.loaded / e.total), rej));
  const lampMats = [];
  gltf.scene.traverse((o) => {
    if (!o.isMesh) return;
    const mats = Array.isArray(o.material) ? o.material : [o.material];
    const clear = mats.some((m) => m.transparent);
    o.castShadow = !clear; o.receiveShadow = true;
    for (const m of mats) {
      if (m.name === meta.lamps.mat && !lampMats.includes(m)) lampMats.push(m);
      if (m.map) m.map.anisotropy = mobile ? 2 : 4;
      if (m.transparent) { m.depthWrite = false; }
    }
  });
  scene.add(gltf.scene);

  // ---- walking rules (2D, x/z): inside any walk rect and outside every blocker
  const R = 0.28;
  const rects = meta.walk.map(([a, b, c2, d2]) => [Math.min(a, c2), Math.min(b, d2), Math.max(a, c2), Math.max(b, d2)]);
  const bR = meta.block.rects.map(([a, b, c2, d2]) => [Math.min(a, c2) - R, Math.min(b, d2) - R, Math.max(a, c2) + R, Math.max(b, d2) + R]);
  const bC = meta.block.circles.map(([x, z, r]) => [x, z, r + R]);
  const inR = (x, z, r) => x >= r[0] && x <= r[2] && z >= r[1] && z <= r[3];
  const ok = (x, z) => rects.some((r) => inR(x, z, r)) && !bR.some((r) => inR(x, z, r)) && !bC.some(([cx, cz, r]) => (x - cx) ** 2 + (z - cz) ** 2 < r * r);
  const eyeY = meta.eye, floorY = meta.floorY ?? 0;
  const pos = new THREE.Vector3(); let yaw = 0, pitch = 0;
  const lookAt = (p, t) => { const v = new THREE.Vector3(t[0] - p[0], t[1] - (p[1] + eyeY - floorY), t[2] - p[2]); yaw = Math.atan2(-v.x, -v.z); pitch = Math.atan2(v.y, Math.hypot(v.x, v.z)); };
  const view = (v) => { pos.set(v.p[0], eyeY, v.p[2]); lookAt(v.p, v.look); };
  const views = Object.fromEntries(meta.views.map((v) => [v.id, v]));
  view(views[meta.start]);
  // bounds of the walkable area -> minimap transform
  const bx0 = Math.min(...rects.map((r) => r[0])) - 1, bz0 = Math.min(...rects.map((r) => r[1])) - 1;
  const bx1 = Math.max(...rects.map((r) => r[2])) + 1, bz1 = Math.max(...rects.map((r) => r[3])) + 1;
  const mmS = Math.min(1 / (bx1 - bx0), 1 / (bz1 - bz0)), mmOx = (1 - (bx1 - bx0) * mmS) / 2, mmOz = (1 - (bz1 - bz0) * mmS) / 2;
  const toMM = (x, z, W) => [(mmOx + (x - bx0) * mmS) * W, (mmOz + (z - bz0) * mmS) * W];
  const fromMM = (u, v) => [bx0 + (u - mmOx) / mmS, bz0 + (v - mmOz) / mmS];

  // ---- UI
  const ui = document.createElement('div'); ui.className = 'walk-ui';
  const btn = (cls, label, html) => { const b = document.createElement('button'); b.type = 'button'; b.className = cls; b.setAttribute('aria-label', label); b.title = label; b.innerHTML = html; return b; };
  const chips = document.createElement('div'); chips.className = 'walk-views'; chips.setAttribute('role', 'group'); chips.setAttribute('aria-label', L.views);
  for (const v of meta.views) {
    const b = btn('walk-chip', v[lang] || v.es, v[lang] || v.es); b.dataset.view = v.id;
    b.addEventListener('click', () => flyTo(v)); chips.append(b);
  }
  const tools = document.createElement('div'); tools.className = 'walk-tools';
  const dn = btn('walk-chip walk-dn', `${L.day} / ${L.night}`, `<span>${L.day}</span><span>${L.night}</span>`);
  dn.setAttribute('aria-pressed', 'false');
  const fs = btn('walk-ico', L.full, '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>');
  const ex = btn('walk-ico', L.exit, '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>');
  tools.append(dn, fs, ex);
  const pad = document.createElement('div'); pad.className = 'walk-pad';
  const arrow = (dir, label, path) => { const b = btn(`walk-ico walk-${dir}`, label, `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="${path}"/></svg>`); b.dataset.dir = dir; return b; };
  pad.append(arrow('fwd', L.fwd, 'M12 19V5M6 11l6-6 6 6'), arrow('left', L.left, 'M15 18l-6-6 6-6'), arrow('back', L.back, 'M12 5v14M6 13l6 6 6-6'), arrow('right', L.right, 'M9 18l6-6-6-6'));
  const help = document.createElement('p'); help.className = 'walk-help'; help.textContent = mobile ? L.help : L.helpK;
  // minimap (top view of the walkable area, you-are-here + heading; click/tap to walk there)
  const MM = mobile ? 104 : 150, mm = document.createElement('canvas'); mm.className = 'walk-map'; mm.width = mm.height = MM * 2;
  mm.style.width = mm.style.height = `${MM}px`; mm.setAttribute('aria-label', L.map); mm.setAttribute('role', 'img');
  // touch joystick (left thumb moves; drag anywhere else to look)
  const joy = document.createElement('div'); joy.className = 'walk-joy'; joy.setAttribute('aria-hidden', 'true'); joy.innerHTML = '<i></i>';
  const touch = matchMedia('(pointer: coarse)').matches;
  if (touch) host.classList.add('has-joy');
  ui.append(chips, tools, pad, help, mm);
  if (touch) ui.append(joy);
  host.append(canvas, ui);

  // ---- state + loop (on demand)
  let raf = 0, alive = true, night = false, fly = null, target = null, last = 0;
  const held = new Set();
  const jv = { x: 0, y: 0 };
  const invalidate = () => { if (!raf && alive) { last = performance.now(); raf = requestAnimationFrame(frame); } };
  function setNight(n) {
    night = n; dn.setAttribute('aria-pressed', String(n)); host.classList.toggle('is-night', n);
    const k = n ? 'night' : 'day';
    sky.material.uniforms.top.value.set(meta.sky[k][0]); sky.material.uniforms.bottom.value.set(meta.sky[k][1]);
    const real = !n && skyTex;
    sky.visible = !real; scene.background = real ? skyTex : null;
    scene.environment = real ? skyEnv : roomEnv;
    scene.fog.color.set(n ? meta.sky.night[1] : (skyTex ? HAZE : meta.fog[0]));
    hemi.color.set(meta.hemi[k][0]); hemi.groundColor.set(meta.hemi[k][1]); hemi.intensity = meta.hemi[k][2] * (real ? 0.55 : 1);
    sun.intensity = meta.sun[k] * (real ? 1.15 : 1); scene.environmentIntensity = n ? 0.08 : (real ? 0.85 : 0.35);
    for (const m of lampMats) m.emissiveIntensity = meta.lamps[k];
    for (const { l, p } of points) l.intensity = n ? p.n : p.i;
    renderer.toneMappingExposure = n ? 1.25 : 1.0;
    invalidate();
  }
  function flyTo(v) {
    const from = { p: pos.clone(), yaw, pitch };
    const to = { p: new THREE.Vector3(v.p[0], eyeY, v.p[2]) };
    lookAt(v.p, v.look); to.yaw = yaw; to.pitch = pitch; yaw = from.yaw; pitch = from.pitch;
    let dy = to.yaw - from.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy));
    fly = { from, to, dy, t0: performance.now(), dur: 1400 };
    target = null;
    chips.querySelectorAll('.walk-chip').forEach((b) => b.toggleAttribute('aria-current', b.dataset.view === v.id));
    invalidate();
  }
  const fwdV = new THREE.Vector3(), sideV = new THREE.Vector3();
  function step(dx, dz) {
    const nx = pos.x + dx, nz = pos.z + dz;
    if (ok(nx, nz)) { pos.x = nx; pos.z = nz; return true; }
    if (ok(nx, pos.z)) { pos.x = nx; return true; }
    if (ok(pos.x, nz)) { pos.z = nz; return true; }
    return false;
  }
  const mmBase = document.createElement('canvas'); mmBase.width = mmBase.height = MM * 2;
  {
    const g = mmBase.getContext('2d'), W = MM * 2;
    g.fillStyle = 'rgba(11,12,14,.72)'; g.beginPath(); g.roundRect(0, 0, W, W, 22); g.fill();
    g.fillStyle = 'rgba(239,230,216,.22)';
    for (const r of rects) { const [a, b] = toMM(r[0], r[1], W), [c2, d2] = toMM(r[2], r[3], W); g.fillRect(a, b, c2 - a, d2 - b); }
    g.fillStyle = 'rgba(11,12,14,.85)';
    for (const r of meta.block.rects) { const [a, b] = toMM(Math.min(r[0], r[2]), Math.min(r[1], r[3]), W), [c2, d2] = toMM(Math.max(r[0], r[2]), Math.max(r[1], r[3]), W); g.fillRect(a, b, c2 - a, d2 - b); }
    for (const [x, z, r] of meta.block.circles) { const [a, b] = toMM(x, z, W); g.beginPath(); g.arc(a, b, Math.max(2, r * mmS * W), 0, 7); g.fill(); }
    g.fillStyle = 'rgba(232,146,90,.9)';
    for (const v of meta.views) { const [a, b] = toMM(v.p[0], v.p[2], W); g.beginPath(); g.arc(a, b, 4, 0, 7); g.fill(); }
  }
  const mg = mm.getContext('2d');
  function drawMap() {
    const W = MM * 2; mg.clearRect(0, 0, W, W); mg.drawImage(mmBase, 0, 0);
    const [a, b] = toMM(pos.x, pos.z, W), h = -yaw - Math.PI / 2;
    mg.fillStyle = 'rgba(255,217,168,.28)'; mg.beginPath(); mg.moveTo(a, b); mg.arc(a, b, 34, h - 0.55, h + 0.55); mg.closePath(); mg.fill();
    mg.fillStyle = '#e8925a'; mg.strokeStyle = '#fff'; mg.lineWidth = 3; mg.beginPath(); mg.arc(a, b, 8, 0, 7); mg.fill(); mg.stroke();
  }
  function frame(now) {
    raf = 0; if (!alive) return;
    const dt = Math.min(0.12, (now - last) / 1000); last = now;
    let moving = false;
    if (fly) {
      const t = Math.min(1, (now - fly.t0) / fly.dur), e = t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
      pos.lerpVectors(fly.from.p, fly.to.p, e); yaw = fly.from.yaw + fly.dy * e; pitch = fly.from.pitch + (fly.to.pitch - fly.from.pitch) * e;
      if (t >= 1) fly = null; moving = true;
    } else {
      const sp = meta.speed * (held.has('shift') ? 1.8 : 1);
      fwdV.set(-Math.sin(yaw), 0, -Math.cos(yaw)); sideV.set(-fwdV.z, 0, fwdV.x);
      let mx = 0, mz = 0;
      if (held.has('fwd')) { mx += fwdV.x; mz += fwdV.z; }
      if (held.has('back')) { mx -= fwdV.x; mz -= fwdV.z; }
      if (held.has('sl')) { mx -= sideV.x; mz -= sideV.z; }
      if (held.has('sr')) { mx += sideV.x; mz += sideV.z; }
      if (jv.x || jv.y) { mx += fwdV.x * -jv.y + sideV.x * jv.x; mz += fwdV.z * -jv.y + sideV.z * jv.x; }
      if (held.has('left')) { yaw += 1.6 * dt; moving = true; }
      if (held.has('right')) { yaw -= 1.6 * dt; moving = true; }
      if (mx || mz) { const n = Math.hypot(mx, mz), k = Math.min(1, n); step(mx / n * k * sp * dt, mz / n * k * sp * dt); moving = true; target = null; }
      if (target) {
        const vx = target.x - pos.x, vz = target.z - pos.z, dist = Math.hypot(vx, vz);
        if (dist < 0.08 || !step(vx / dist * Math.min(dist, meta.speed * dt), vz / dist * Math.min(dist, meta.speed * dt))) target = null;
        else {
          let dy = Math.atan2(-vx, -vz) - yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); yaw += dy * Math.min(1, dt * 2.2);
          moving = true;
        }
      }
    }
    camera.position.set(pos.x, eyeY + (moving && !fly ? Math.sin(now / 160) * 0.012 : 0), pos.z);
    camera.rotation.set(pitch, yaw, 0);
    renderer.render(scene, camera); drawMap();
    if (moving || fly || target || held.size || jv.x || jv.y) invalidate();
  }

  // ---- input
  let drag = null;
  canvas.addEventListener('pointerdown', (e) => { canvas.setPointerCapture(e.pointerId); drag = { x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, t: performance.now() }; canvas.focus({ preventScroll: true }); });
  canvas.addEventListener('pointermove', (e) => {
    if (!drag) return;
    const k = (e.pointerType === 'touch' ? 0.0055 : 0.0042);
    yaw += (e.clientX - drag.x) * k; pitch = Math.max(-1.2, Math.min(1.2, pitch + (e.clientY - drag.y) * k));
    drag.x = e.clientX; drag.y = e.clientY; fly = null; invalidate();
  });
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(), floorPlane = new THREE.Plane(new THREE.Vector3(0, 1, 0), -floorY), hit = new THREE.Vector3();
  canvas.addEventListener('pointerup', (e) => {
    if (!drag) return;
    const moved = Math.hypot(e.clientX - drag.sx, e.clientY - drag.sy), quick = performance.now() - drag.t < 350;
    drag = null;
    if (moved < 8 && quick) { // tap: walk to that point on the floor
      const r = canvas.getBoundingClientRect(); ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
      ray.setFromCamera(ndc, camera);
      if (ray.ray.intersectPlane(floorPlane, hit) && hit.distanceTo(camera.position) < 40) { target = hit.clone(); fly = null; invalidate(); }
    }
  });
  canvas.addEventListener('pointercancel', () => { drag = null; });
  const KEYS = { KeyW: 'fwd', ArrowUp: 'fwd', KeyS: 'back', ArrowDown: 'back', KeyA: 'sl', KeyD: 'sr', ArrowLeft: 'left', ArrowRight: 'right', ShiftLeft: 'shift', ShiftRight: 'shift' };
  canvas.addEventListener('keydown', (e) => { const k = KEYS[e.code]; if (k) { e.preventDefault(); held.add(k); invalidate(); } });
  canvas.addEventListener('keyup', (e) => { const k = KEYS[e.code]; if (k) held.delete(k); });
  canvas.addEventListener('blur', () => held.clear());
  for (const b of pad.querySelectorAll('[data-dir]')) {
    const k = b.dataset.dir;
    const on = (e) => { e.preventDefault(); held.add(k); invalidate(); }, off = () => held.delete(k);
    b.addEventListener('pointerdown', on); b.addEventListener('pointerup', off); b.addEventListener('pointerleave', off); b.addEventListener('pointercancel', off);
    b.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') on(e); }); b.addEventListener('keyup', off);
  }
  mm.addEventListener('pointerdown', (e) => {
    const r = mm.getBoundingClientRect(), [x, z] = fromMM((e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height);
    if (ok(x, z)) { target = new THREE.Vector3(x, floorY, z); fly = null; invalidate(); }
  });
  let jp = null;
  const knob = joy.firstChild, JR = 46;
  joy.addEventListener('pointerdown', (e) => { e.preventDefault(); joy.setPointerCapture(e.pointerId); const r = joy.getBoundingClientRect(); jp = { cx: r.left + r.width / 2, cy: r.top + r.height / 2 }; jmove(e); });
  const jmove = (e) => {
    if (!jp) return;
    let dx = e.clientX - jp.cx, dy = e.clientY - jp.cy; const d = Math.hypot(dx, dy); if (d > JR) { dx *= JR / d; dy *= JR / d; }
    knob.style.transform = `translate(${dx}px,${dy}px)`; jv.x = dx / JR; jv.y = dy / JR; target = null; fly = null; invalidate();
  };
  joy.addEventListener('pointermove', jmove);
  const jend = () => { jp = null; jv.x = jv.y = 0; knob.style.transform = ''; };
  joy.addEventListener('pointerup', jend); joy.addEventListener('pointercancel', jend);
  dn.addEventListener('click', () => setNight(!night));
  fs.addEventListener('click', () => { if (document.fullscreenElement) document.exitFullscreen?.(); else host.requestFullscreen?.().catch(() => {}); });
  const ro = new ResizeObserver(() => {
    const w = host.clientWidth, h = host.clientHeight; if (!w || !h) return;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); invalidate();
  });
  ro.observe(host);
  const io = new IntersectionObserver(([en]) => { if (!en.isIntersecting) held.clear(); });
  io.observe(host);

  sun.shadow.needsUpdate = true; renderer.shadowMap.needsUpdate = true;
  chips.querySelector(`[data-view="${meta.start}"]`)?.setAttribute('aria-current', '');
  setNight(false);

  function dispose() {
    alive = false; cancelAnimationFrame(raf); ro.disconnect(); io.disconnect();
    scene.traverse((o) => {
      if (o.geometry) o.geometry.dispose();
      const ms = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : [];
      for (const m of ms) { for (const k in m) if (m[k]?.isTexture) m[k].dispose(); m.dispose(); }
    });
    roomEnv.dispose(); skyEnv?.dispose(); skyTex?.dispose(); pm.dispose(); renderer.dispose(); renderer.forceContextLoss?.();
    canvas.remove(); ui.remove();
  }
  ex.addEventListener('click', () => host.dispatchEvent(new CustomEvent('walk:exit', { bubbles: true })));
  // test / poster hook
  host.__walk = { view: (vid) => { view(views[vid]); fly = null; invalidate(); }, setNight, render: () => { camera.position.set(pos.x, eyeY, pos.z); camera.rotation.set(pitch, yaw, 0); renderer.render(scene, camera); }, canvas, pos, ok };
  return { dispose, setNight, flyTo: (vid) => flyTo(views[vid]) };
}
