import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

gsap.registerPlugin(ScrollTrigger);

const params = new URLSearchParams(window.location.search);
const showHud = params.get('hud') !== '0';
const forcedReduced = params.get('reduced') === '1';

const hudEl = document.getElementById('hud');
const navEl = document.querySelector('.beat-nav');
if (!showHud) {
  hudEl.classList.add('hidden');
  navEl.classList.add('hidden');
}

const canvas = document.getElementById('gl-canvas');
const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  powerPreference: 'high-performance',
  preserveDrawingBuffer: true,
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.AgXToneMapping ?? THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;

const scene = new THREE.Scene();
// Match Blender world linear (0.025, 0.028, 0.035)
scene.background = new THREE.Color().setRGB(0.025, 0.028, 0.035, THREE.LinearSRGBColorSpace);

// Ambient hemisphere fill + 3-point lighting matching Blender positions (Y-up converted)
const hemi = new THREE.HemisphereLight(0xdce6f5, 0x3b3834, 0.55);
scene.add(hemi);

function blToThree(x, y, z) {
  return new THREE.Vector3(x, z, -y);
}

const keyLight = new THREE.DirectionalLight(0xfff0dc, 2.2);
keyLight.position.copy(blToThree(-3.8, -1.5, 4.2));
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xc7e0ff, 0.85);
fillLight.position.copy(blToThree(4.2, -2.2, 2.8));
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffd1ad, 1.45);
rimLight.position.copy(blToThree(0.5, 5.6, 4.0));
scene.add(rimLight);

const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 0.1, 100);
const reducedQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
let isReducedMotion = forcedReduced || reducedQuery.matches;

let seqData = null;
let loadedRoot = null;
let currentProgress = 0;
let isDestroyed = false;
let scrollTriggerInstance = null;

const tmpPosA = new THREE.Vector3();
const tmpPosB = new THREE.Vector3();
const tmpQuatA = new THREE.Quaternion();
const tmpQuatB = new THREE.Quaternion();

function snapReducedProgress(p) {
  const stops = [0, 0.25, 0.5, 0.75, 1];
  let best = stops[0];
  let bestDist = Infinity;
  for (const s of stops) {
    const d = Math.abs(p - s);
    if (d < bestDist) {
      bestDist = d;
      best = s;
    }
  }
  return best;
}

function applyProgress(rawProgress) {
  if (!seqData || isDestroyed) return;
  const clamped = Math.max(0, Math.min(1, rawProgress));
  const p = isReducedMotion ? snapReducedProgress(clamped) : clamped;
  currentProgress = p;

  const frames = seqData.frames;
  const maxIdx = frames.length - 1;
  const exactIdx = p * maxIdx;
  const i0 = Math.floor(exactIdx);
  const i1 = Math.min(maxIdx, i0 + 1);
  const alpha = exactIdx - i0;

  const f0 = frames[i0];
  const f1 = frames[i1];

  tmpPosA.set(...f0.three_pos);
  tmpPosB.set(...f1.three_pos);
  camera.position.lerpVectors(tmpPosA, tmpPosB, alpha);

  tmpQuatA.set(...f0.three_quat_xyzw);
  tmpQuatB.set(...f1.three_quat_xyzw);
  camera.quaternion.slerpQuaternions(tmpQuatA, tmpQuatB, alpha);

  const lensMm = THREE.MathUtils.lerp(f0.lens_mm, f1.lens_mm, alpha);
  const fovYDeg = THREE.MathUtils.radToDeg(
    2 * Math.atan(seqData.sensor_height_mm / (2 * lensMm)),
  );
  if (Math.abs(camera.fov - fovYDeg) > 1e-4) {
    camera.fov = fovYDeg;
    camera.updateProjectionMatrix();
  }

  renderer.render(scene, camera);

  if (showHud) {
    hudEl.textContent =
      `p=${p.toFixed(3)} | frame=${exactIdx.toFixed(1)} | lens=${lensMm.toFixed(1)}mm | ` +
      `fovY=${fovYDeg.toFixed(2)}deg | pos=(${camera.position.x.toFixed(2)}, ${camera.position.y.toFixed(2)}, ${camera.position.z.toFixed(2)}) | ` +
      `calls=${renderer.info.render.calls} tris=${renderer.info.render.triangles} | reduced=${isReducedMotion}`;
  }
}

function onResize() {
  if (isDestroyed) return;
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(w, h, false);
  ScrollTrigger.refresh();
  applyProgress(currentProgress);
}

function scrollToProgress(p) {
  const maxScroll = document.documentElement.scrollHeight - window.innerHeight;
  window.scrollTo({ top: Math.round(p * maxScroll), behavior: 'instant' });
}

document.querySelectorAll('.beat-nav button').forEach((btn) => {
  btn.addEventListener('click', () => {
    scrollToProgress(Number(btn.dataset.p));
  });
});

function onReducedChange() {
  isReducedMotion = forcedReduced || reducedQuery.matches;
  applyProgress(currentProgress);
}
reducedQuery.addEventListener('change', onReducedChange);
window.addEventListener('resize', onResize);

function disposeObject3D(root) {
  if (!root) return;
  root.traverse((obj) => {
    if (obj.geometry) obj.geometry.dispose();
    if (obj.material) {
      const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
      for (const m of mats) {
        for (const key of Object.keys(m)) {
          const val = m[key];
          if (val && typeof val.dispose === 'function') val.dispose();
        }
        m.dispose();
      }
    }
  });
}

function destroy() {
  if (isDestroyed) return;
  isDestroyed = true;
  if (scrollTriggerInstance) {
    scrollTriggerInstance.kill();
    scrollTriggerInstance = null;
  }
  window.removeEventListener('resize', onResize);
  reducedQuery.removeEventListener('change', onReducedChange);
  disposeObject3D(loadedRoot);
  if (loadedRoot) scene.remove(loadedRoot);
  renderer.dispose();
}

window.__parity = {
  getState: () => ({
    ready: Boolean(seqData && loadedRoot),
    destroyed: isDestroyed,
    progress: Number(currentProgress.toFixed(4)),
    cameraPos: camera.position.toArray().map((n) => Number(n.toFixed(6))),
    cameraQuat: camera.quaternion.toArray().map((n) => Number(n.toFixed(6))),
    fovY: Number(camera.fov.toFixed(5)),
    aspect: Number(camera.aspect.toFixed(5)),
    reducedMotion: isReducedMotion,
    renderInfo: {
      calls: renderer.info.render.calls,
      triangles: renderer.info.render.triangles,
      geometries: renderer.info.memory.geometries,
      textures: renderer.info.memory.textures,
    },
  }),
  scrollToProgress,
  applyProgress,
  destroy,
};

async function init() {
  const [seqResp, gltf] = await Promise.all([
    fetch('/assets/camera_sequence.json').then((r) => {
      if (!r.ok) throw new Error(`HTTP ${r.status} fetching camera_sequence.json`);
      return r.json();
    }),
    new GLTFLoader().loadAsync('/assets/scene.glb'),
  ]);

  seqData = seqResp;
  loadedRoot = gltf.scene;
  scene.add(loadedRoot);

  camera.near = seqData.clip_start;
  camera.far = seqData.clip_end;
  camera.updateProjectionMatrix();

  scrollTriggerInstance = ScrollTrigger.create({
    trigger: '#scroll-stage',
    start: 'top top',
    end: 'bottom bottom',
    scrub: true,
    onUpdate(self) {
      applyProgress(self.progress);
    },
  });

  const initialP = params.has('p') ? Number(params.get('p')) : 0;
  if (params.has('p')) {
    scrollToProgress(initialP);
  }
  applyProgress(initialP);
}

init().catch((err) => {
  console.error('Parity prototype failed:', err);
  hudEl.textContent = `ERROR: ${err.message}`;
});
