// Cuadrano Estudio · pano360.js: 360° room viewer for the "Casa Empordà (concepto)" Cycles panoramas.
// Loaded only on visor-3d.html?s=casa. three.js r170 (vendored, MIT). Drag to look, wheel/pinch to zoom,
// room chips + day/dusk toggle. Renders only while something changes (or during the slow idle drift).
import * as THREE from './vendor/three.module.min.js';

const BASE = new URL('.', import.meta.url).href;
const T = {
  es: { rooms: 'Estancias', day: 'Día', dusk: 'Atardecer', full: 'Pantalla completa', exit: 'Salir', help: 'Arrastra para mirar · rueda o pellizco para acercar' },
  en: { rooms: 'Rooms', day: 'Day', dusk: 'Dusk', full: 'Full screen', exit: 'Exit', help: 'Drag to look around · scroll or pinch to zoom' },
  ca: { rooms: 'Estances', day: 'Dia', dusk: 'Capvespre', full: 'Pantalla completa', exit: 'Sortir', help: 'Arrossega per mirar · roda o pessic per apropar' },
};

export async function mountPano(host, { rooms, lang = 'es', mobile = false } = {}) {
  const L = T[lang] || T.es;
  const canvas = document.createElement('canvas');
  canvas.className = 'walk-canvas'; canvas.tabIndex = 0; canvas.setAttribute('aria-label', L.help);
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, mobile ? 1.5 : 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(mobile ? 80 : 72, 1, 0.1, 1000);
  camera.rotation.order = 'YXZ';
  const geo = new THREE.SphereGeometry(500, 64, 40); geo.scale(-1, 1, 1);
  const mat = new THREE.MeshBasicMaterial({ color: 0xffffff });
  const sphere = new THREE.Mesh(geo, mat); scene.add(sphere);
  host.append(canvas);

  const loader = new THREE.TextureLoader();
  const cache = new Map();
  const res = mobile ? 2048 : 4096;
  const load = (url) => {
    if (!cache.has(url)) cache.set(url, new Promise((ok, ko) => loader.load(url, (t) => {
      t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy()); t.generateMipmaps = true; ok(t);
    }, undefined, ko)));
    return cache.get(url);
  };
  let yaw = rooms[0].yaw ?? 0, pitch = 0, fov = camera.fov, room = rooms[0], light = 'day', dirty = true, idle = true;
  const url = (r, l) => `${BASE}${r.path}/${l}_a_${res}.webp?v=a11cd1ca`;
  async function show(r, l) {
    room = r; light = l;
    const t = await load(url(r, l));
    if (room !== r || light !== l) return;
    mat.map = t; mat.needsUpdate = true; dirty = true;
    chips.querySelectorAll('button').forEach((b) => b.toggleAttribute('aria-current', b.dataset.id === r.id));
    dn.setAttribute('aria-pressed', String(l === 'dusk'));
    load(url(r, l === 'day' ? 'dusk' : 'day')).catch(() => {}); // prefetch the other light
  }

  // ---- UI (same look as the walkthrough UI)
  const ui = document.createElement('div'); ui.className = 'walk-ui';
  const btn = (cls, label, html) => { const b = document.createElement('button'); b.type = 'button'; b.className = cls; b.setAttribute('aria-label', label); b.innerHTML = html; return b; };
  const chips = document.createElement('div'); chips.className = 'pano-rooms'; chips.setAttribute('role', 'group'); chips.setAttribute('aria-label', L.rooms);
  for (const r of rooms) {
    const b = btn('walk-chip', r[lang] || r.es, r[lang] || r.es); b.dataset.id = r.id;
    b.addEventListener('click', () => { yaw = r.yaw ?? yaw; pitch = 0; show(r, light); });
    chips.append(b);
  }
  const tools = document.createElement('div'); tools.className = 'walk-tools';
  const dn = btn('walk-chip walk-dn', `${L.day} / ${L.dusk}`, `<span>${L.day}</span><span>${L.dusk}</span>`);
  const fs = btn('walk-ico', L.full, '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>');
  const ex = btn('walk-ico', L.exit, '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>');
  tools.append(dn, fs, ex);
  const help = document.createElement('p'); help.className = 'walk-help'; help.textContent = L.help;
  ui.append(tools, chips, help); host.append(ui);
  dn.addEventListener('click', () => show(room, light === 'day' ? 'dusk' : 'day'));
  fs.addEventListener('click', () => { if (document.fullscreenElement) document.exitFullscreen?.(); else host.requestFullscreen?.().catch(() => {}); });
  ex.addEventListener('click', () => host.dispatchEvent(new CustomEvent('walk:exit', { bubbles: true })));

  // ---- input: drag to look, wheel / pinch to zoom, arrows
  const ptrs = new Map(); let pinch0 = 0, fov0 = fov;
  canvas.addEventListener('pointerdown', (e) => { canvas.setPointerCapture(e.pointerId); ptrs.set(e.pointerId, [e.clientX, e.clientY]); idle = false; if (ptrs.size === 2) { const [a, b] = [...ptrs.values()]; pinch0 = Math.hypot(a[0] - b[0], a[1] - b[1]); fov0 = fov; } });
  canvas.addEventListener('pointermove', (e) => {
    if (!ptrs.has(e.pointerId)) return;
    const [px, py] = ptrs.get(e.pointerId); ptrs.set(e.pointerId, [e.clientX, e.clientY]);
    if (ptrs.size === 2) { const [a, b] = [...ptrs.values()]; const d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch0) fov = Math.max(35, Math.min(95, fov0 * pinch0 / d)); dirty = true; return; }
    const k = (fov / 75) * 0.0042;
    yaw -= (e.clientX - px) * k; pitch = Math.max(-1.35, Math.min(1.35, pitch + (e.clientY - py) * k)); dirty = true;
  });
  const up = (e) => { ptrs.delete(e.pointerId); pinch0 = 0; };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
  canvas.addEventListener('wheel', (e) => { e.preventDefault(); idle = false; fov = Math.max(35, Math.min(95, fov + e.deltaY * 0.03)); dirty = true; }, { passive: false });
  canvas.addEventListener('keydown', (e) => {
    const m = { ArrowLeft: [-.08, 0], ArrowRight: [.08, 0], ArrowUp: [0, -.06], ArrowDown: [0, .06] }[e.key];
    if (m) { e.preventDefault(); idle = false; yaw += m[0]; pitch = Math.max(-1.35, Math.min(1.35, pitch - m[1])); dirty = true; }
    if (e.key === 'Escape') host.dispatchEvent(new CustomEvent('walk:exit', { bubbles: true }));
  });

  const resize = () => { const r = host.getBoundingClientRect(); renderer.setSize(r.width, r.height, false); camera.aspect = r.width / Math.max(1, r.height); camera.updateProjectionMatrix(); dirty = true; };
  const ro = new ResizeObserver(resize); ro.observe(host); resize();
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let raf = 0, alive = true;
  const loop = () => {
    if (!alive) return;
    raf = requestAnimationFrame(loop);
    if (document.hidden) return;
    if (idle && !still) { yaw += 0.0007; dirty = true; }
    if (!dirty) return;
    dirty = false;
    camera.fov = fov; camera.updateProjectionMatrix();
    camera.rotation.set(pitch, -yaw, 0);
    renderer.render(scene, camera);
  };
  await show(rooms[0], 'day');
  loop();
  return { dispose() { alive = false; cancelAnimationFrame(raf); ro.disconnect(); renderer.dispose(); geo.dispose(); mat.dispose(); cache.forEach((p) => p.then((t) => t.dispose()).catch(() => {})); canvas.remove(); ui.remove(); } };
}
