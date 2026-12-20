// SeaSurge hero animation: gum-style pack → blister slides out → tab pops → drops into a 500ml bottle → fizz.
// Built with three.js and bundled by `npm run build:3d` into public/hero3d.js.
import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";

const LIME = "#3df5d0"; // surge aqua (brand accent)
const NAVY = "#0b2a37";
const LOOP = 12; // seconds

// ---------- timing helpers ----------
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const seg = (t, a, b) => clamp((t - a) / (b - a));
const easeInOut = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const easeOut = (x) => 1 - Math.pow(1 - x, 3);
const easeOutBack = (x) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const lerp = (a, b, x) => a + (b - a) * x;
const rand = (i, k = 1) => { const s = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return s - Math.floor(s); };

// Timeline (seconds)
const T = {
  slide: [1.6, 3.0],
  pop: [3.0, 3.8],
  fly: [3.8, 5.4],
  drop: [5.4, 6.1],
  fizz: [6.1, 10.2],
  camB: [3.6, 5.2],
  camC: [5.9, 7.4],
  fadeOut: [11.3, 12],
};
const STEP_AT = (t) => (t < 1.6 ? -1 : t < 4.0 ? 0 : t < 6.3 ? 1 : t < 11.3 ? 2 : -1);

// ---------- textures ----------
function canvasTex(w, h, draw, renderer) {
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  draw(c.getContext("2d"), w, h);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function drawLabel(g, w, h) {
  g.fillStyle = NAVY; g.fillRect(0, 0, w, h);
  // aqua edge + racing stripes
  g.fillStyle = LIME; g.fillRect(0, 0, 18, h);
  g.save(); g.translate(w * 0.80, 0); g.transform(1, 0, -0.26, 1, 0, 0);
  g.fillRect(0, 0, 62, h); g.fillRect(96, 0, 36, h); g.fillStyle = "#e9e9e9"; g.fillRect(156, 0, 14, h);
  g.restore();
  // stats row
  const stat = (x, big, unit, small) => {
    g.fillStyle = "#fff"; g.font = '600 52px "IBM Plex Mono", monospace'; g.fillText(big, x, 104);
    const bw = g.measureText(big).width;
    g.font = '600 26px "IBM Plex Mono", monospace'; g.fillText(unit, x + bw + 4, 104);
    g.fillStyle = "#8aa3ab"; g.font = '400 20px "IBM Plex Mono", monospace'; g.fillText(small, x, 138);
  };
  stat(70, "250", "MG", "SODIUM"); stat(290, "100", "MG", "POTASSIUM"); stat(510, "0", "G", "SUGAR");
  g.fillStyle = "#24505f"; g.fillRect(262, 64, 2, 80); g.fillRect(482, 64, 2, 80);
  // logo
  g.fillStyle = "#f4f1ea"; g.font = 'italic 300 96px "Archivo", "Arial Black", sans-serif';
  g.fillText("SEA", 58, 350);
  const sw = g.measureText("SEA").width;
  g.font = 'italic 900 96px "Archivo", "Arial Black", sans-serif';
  g.fillText("SURGE", 58 + sw, 350);
  const lw = 58 + sw + g.measureText("SURGE").width + 8;
  // the crest: a blade rising past the word (same shape as the logo)
  g.fillStyle = LIME; g.beginPath();
  g.moveTo(lw, 350); g.bezierCurveTo(lw + 12, 295, lw + 43, 257, lw + 79, 238);
  g.bezierCurveTo(lw + 59, 264, lw + 47, 295, lw + 40, 350); g.closePath(); g.fill();
  // banner
  g.save(); g.translate(66, 408); g.transform(1, 0, -0.21, 1, 0, 0);
  g.fillStyle = LIME; g.fillRect(0, 0, 560, 82);
  g.fillStyle = "#06202b"; g.font = 'italic 800 50px "Archivo", "Arial Black", sans-serif';
  g.textAlign = "center"; g.fillText("ELECTROLYTE TABS", 288, 60);
  g.restore();
  g.textAlign = "left";
  g.fillStyle = "#b8c6c8"; g.font = '400 24px "IBM Plex Mono", monospace';
  g.fillText("10 TABS · 1 TAB PER 500ML", 70, 548);
  g.fillStyle = LIME; g.fillText("ORIGINAL · 0 ADDITIVES", 70, 584);
}

function drawSide(g, w, h) {
  g.fillStyle = NAVY; g.fillRect(0, 0, w, h);
  g.fillStyle = LIME; g.fillRect(0, h - 10, w, 10);
  g.fillStyle = "#c9d3d3"; g.font = '500 30px "IBM Plex Mono", monospace';
  g.fillText("SUGAR-FREE ELECTROLYTE TABS", 60, 80);
  g.fillStyle = LIME; g.textAlign = "right"; g.fillText("POP · DROP · DRINK", w - 60, 80); g.textAlign = "left";
}

// ---------- geometry ----------
function tabletGeometry(r = 0.17, h = 0.075) {
  const pts = [];
  const n = 10;
  pts.push(new THREE.Vector2(0, -h / 2));
  for (let i = 0; i <= n; i++) {
    const a = -Math.PI / 2 + (Math.PI * i) / n;
    pts.push(new THREE.Vector2(r - h / 2 + Math.cos(a) * (h / 2), Math.sin(a) * (h / 2)));
  }
  pts.push(new THREE.Vector2(0, h / 2));
  return new THREE.LatheGeometry(pts, 48);
}

function bottleProfile(scale = 1) {
  const p = [
    [0.86, 0], [0.97, 0.06], [1.0, 0.2], [1.0, 1.05], [0.95, 1.2], [1.0, 1.35],
    [1.0, 3.9], [0.95, 4.05], [1.0, 4.2], [1.0, 4.45], [0.92, 4.8], [0.72, 5.15], [0.5, 5.4], [0.42, 5.55], [0.42, 5.8],
  ];
  return p.map(([r, y]) => new THREE.Vector2(r * scale, y));
}

// Fresnel "glass on black": transparent centre, bright edges
function fresnelMaterial(color, base, intensity, power) {
  return new THREE.ShaderMaterial({
    uniforms: { uColor: { value: new THREE.Color(color) }, uBase: { value: base }, uInt: { value: intensity }, uPow: { value: power } },
    vertexShader: `varying vec3 vN; varying vec3 vV;
      void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `uniform vec3 uColor; uniform float uBase, uInt, uPow; varying vec3 vN; varying vec3 vV;
      void main(){ float f = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), uPow); vec3 c = uColor * (uBase + f*uInt);
        gl_FragColor = vec4(c, max(c.r, max(c.g, c.b))); }`,
    // premultiplied additive: adds light without blacking out what's behind the transparent canvas
    transparent: true, depthWrite: false, side: THREE.DoubleSide,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor,
    toneMapped: false,
  });
}

// ---------- scene ----------
export function initHero3D(container, opts = {}) {
  const coarse = window.matchMedia("(pointer: coarse)").matches || Math.min(screen.width, screen.height) < 600;
  const canvas = document.createElement("canvas");
  canvas.className = "h3d-canvas";
  // inline layout so the canvas can never affect page height, even if the stylesheet is stale or missing
  canvas.style.cssText = "position:absolute;left:0;top:0;width:100%;height:100%;display:block;z-index:1;" +
    "-webkit-mask-image:radial-gradient(closest-side,#000 78%,transparent 100%);mask-image:radial-gradient(closest-side,#000 78%,transparent 100%);";
  canvas.setAttribute("aria-hidden", "true");
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: !!opts.capture });
  let pixelRatio = Math.min(window.devicePixelRatio || 1, coarse ? 1.5 : 2);
  renderer.setPixelRatio(pixelRatio);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.55;

  const camera = new THREE.PerspectiveCamera(35, 1, 0.1, 100);

  // lights
  scene.add(new THREE.HemisphereLight(0xffffff, 0x1a1a1a, 0.55));
  const key = new THREE.DirectionalLight(0xffffff, 2.4);
  key.position.set(4, 9, 7);
  key.castShadow = true;
  key.shadow.mapSize.set(coarse ? 1024 : 2048, coarse ? 1024 : 2048);
  Object.assign(key.shadow.camera, { left: -6, right: 12, top: 8, bottom: -6, near: 1, far: 30 });
  key.shadow.radius = 6;
  key.shadow.bias = -0.0004;
  scene.add(key);
  const rim = new THREE.DirectionalLight(0xffdcaa, 1.6);
  rim.position.set(-6, 4, -6);
  scene.add(rim);
  const limeFill = new THREE.PointLight(0x3df5d0, 3, 7, 2);
  limeFill.position.set(1, 1.2, 2.6);
  scene.add(limeFill);

  // ground shadow catcher
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ opacity: 0.45 }));
  ground.rotation.x = -Math.PI / 2;
  ground.position.y = -0.25;
  ground.receiveShadow = true;
  scene.add(ground);

  // ----- pack -----
  const pack = new THREE.Group();
  scene.add(pack);
  const SW = 3.2, SH = 0.45, SD = 1.9, TH = 0.03;
  const black = new THREE.MeshStandardMaterial({ color: 0x0b2a37, roughness: 0.55, metalness: 0.1 });
  const labelTex = canvasTex(1024, 608, drawLabel, renderer);
  const labelMat = new THREE.MeshStandardMaterial({ map: labelTex, roughness: 0.45, metalness: 0.05 });
  const sideTex = canvasTex(1024, 144, drawSide, renderer);
  const sideMat = new THREE.MeshStandardMaterial({ map: sideTex, roughness: 0.5 });

  const top = new THREE.Mesh(new THREE.BoxGeometry(SW, TH, SD), [black, black, labelMat, black, black, black]);
  top.position.y = SH / 2 - TH / 2;
  const bottom = new THREE.Mesh(new THREE.BoxGeometry(SW, TH, SD), black);
  bottom.position.y = -SH / 2 + TH / 2;
  const front = new THREE.Mesh(new THREE.BoxGeometry(SW, SH, TH), [black, black, black, black, sideMat, black]);
  front.position.z = SD / 2 - TH / 2;
  const back = new THREE.Mesh(new THREE.BoxGeometry(SW, SH, TH), black);
  back.position.z = -SD / 2 + TH / 2;
  const endCap = new THREE.Mesh(new THREE.BoxGeometry(TH, SH, SD), black);
  endCap.position.x = -SW / 2 + TH / 2;
  // lime lip around the open end
  const lipMat = new THREE.MeshStandardMaterial({ color: LIME, roughness: 0.4, emissive: 0x0a3a32 });
  const lipT = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.035, SD), lipMat); lipT.position.set(SW / 2 - 0.02, SH / 2 - 0.01, 0);
  const lipB = lipT.clone(); lipB.position.y = -SH / 2 + 0.01;
  [top, bottom, front, back, endCap, lipT, lipB].forEach((m) => { m.castShadow = true; m.receiveShadow = true; pack.add(m); });

  // ----- blister card -----
  const card = new THREE.Group();
  card.position.y = -0.1;
  pack.add(card);
  const foil = new THREE.MeshStandardMaterial({ color: 0xdfe4e8, metalness: 0.92, roughness: 0.3 });
  const plate = new THREE.Mesh(new THREE.BoxGeometry(3.0, 0.03, 1.7), foil);
  plate.castShadow = true; plate.receiveShadow = true;
  card.add(plate);
  const domeGeo = new THREE.SphereGeometry(0.22, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2);
  const domeMat = new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.32, roughness: 0.04, clearcoat: 1, clearcoatRoughness: 0.05, depthWrite: false });
  const tabGeo = tabletGeometry();
  const tabMat = new THREE.MeshStandardMaterial({ color: 0xf6f6f3, roughness: 0.6 });
  const grooveGeo = new THREE.BoxGeometry(0.2, 0.008, 0.018);
  const grooveMat = new THREE.MeshStandardMaterial({ color: 0xc5cacd, roughness: 0.8 });
  const makeTablet = () => {
    const g = new THREE.Group();
    const body = new THREE.Mesh(tabGeo, tabMat); body.castShadow = true;
    const groove = new THREE.Mesh(grooveGeo, grooveMat); groove.position.y = 0.036;
    g.add(body, groove);
    return g;
  };
  const xs = [-1.1, -0.55, 0, 0.55, 1.1], zs = [-0.42, 0.42];
  const HERO = { x: 1.1, z: 0.42 };
  let heroDome = null, tornFoil = null;
  for (const x of xs) for (const z of zs) {
    const dome = new THREE.Mesh(domeGeo, domeMat);
    dome.scale.y = 0.55; dome.position.set(x, 0.015, z); dome.renderOrder = 2;
    card.add(dome);
    if (x === HERO.x && z === HERO.z) {
      heroDome = dome;
      tornFoil = new THREE.Mesh(new THREE.RingGeometry(0.05, 0.22, 24, 1), new THREE.MeshStandardMaterial({ color: 0x8e9aa3, metalness: 0.7, roughness: 0.5, side: THREE.DoubleSide }));
      tornFoil.rotation.x = -Math.PI / 2; tornFoil.position.set(x, 0.017, z);
      card.add(tornFoil);
      continue;
    }
    const tab = makeTablet(); tab.position.set(x, 0.05, z); card.add(tab);
  }
  const hero = makeTablet();
  scene.add(hero);

  // ----- bottle -----
  const BX = 5.5, BY = -0.25, BS = 0.75; // bottle x, floor, scale
  const bottle = new THREE.Group();
  bottle.position.set(BX, BY, 0);
  bottle.scale.setScalar(BS);
  scene.add(bottle);
  const WATER_TOP = 4.1; // local
  const waterPts = bottleProfile(0.955).filter((p) => p.y <= WATER_TOP);
  waterPts.push(new THREE.Vector2(waterPts[waterPts.length - 1].x, WATER_TOP), new THREE.Vector2(0, WATER_TOP));
  const waterMat = fresnelMaterial(0x7fd4ff, 0.05, 0.55, 1.6);
  const water = new THREE.Mesh(new THREE.LatheGeometry(waterPts, 64), waterMat);
  water.renderOrder = 1;
  bottle.add(water);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(0.82, 48), fresnelMaterial(0x7fd4ff, 0.12, 0, 1));
  floor.rotation.x = -Math.PI / 2; floor.position.y = 0.01; bottle.add(floor);
  const glass = new THREE.Mesh(new THREE.LatheGeometry(bottleProfile(1), 64), fresnelMaterial(0xffffff, 0.02, 1.5, 2.2));
  // a soft vertical highlight down the front of the bottle
  const streak = new THREE.Mesh(new THREE.PlaneGeometry(0.09, 2.6), fresnelMaterial(0xffffff, 0.16, 0, 1));
  streak.position.set(-0.45, 2.7, 0.88); streak.rotation.y = -0.45;
  bottle.add(streak);
  glass.renderOrder = 3;
  bottle.add(glass);
  const ripple = new THREE.Mesh(new THREE.RingGeometry(0.1, 0.16, 48), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false }));
  ripple.rotation.x = -Math.PI / 2; ripple.position.y = WATER_TOP + 0.005; ripple.renderOrder = 4;
  bottle.add(ripple);
  // bubbles
  const NB = 80;
  const bubbles = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.85, depthWrite: false }), NB);
  bubbles.renderOrder = 2;
  bottle.add(bubbles);
  const dummy = new THREE.Object3D();

  // ----- camera shots -----
  const shot0 = { pos: new THREE.Vector3(0.2, 3.3, 6.8), look: new THREE.Vector3(0.1, -0.1, 0) };
  const shotA = { pos: new THREE.Vector3(1.3, 4.6, 9.2), look: new THREE.Vector3(1.3, -0.05, 0.2) };
  const shotB = { pos: new THREE.Vector3(4.0, 4.3, 12.8), look: new THREE.Vector3(4.2, 2.2, 0) };
  const shotC = { pos: new THREE.Vector3(5.1, 2.8, 8.4), look: new THREE.Vector3(5.4, 1.6, 0) };
  const camPos = new THREE.Vector3(), camLook = new THREE.Vector3();

  // ----- caption overlay -----
  const steps = [...container.querySelectorAll("[data-h3d-step]")];

  const v = new THREE.Vector3();
  const p1 = new THREE.Vector3(), p2 = new THREE.Vector3(), p3 = new THREE.Vector3(), ctrl = new THREE.Vector3();

  function update(t) {
    // pack sway, then settle
    const settle = seg(t, 1.2, 1.9);
    pack.rotation.y = -0.32 + Math.sin(t * 1.3) * 0.16 * (1 - settle);
    pack.position.y = Math.sin(t * 1.6) * 0.05 * (1 - settle);
    const slide = easeInOut(seg(t, ...T.slide));
    card.position.x = slide * 2.3;

    // hero dome bursts on pop
    const burst = seg(t, T.pop[0], T.pop[0] + 0.15);
    heroDome.scale.set(1 - burst, 0.55 * (1 - burst), 1 - burst);
    heroDome.visible = burst < 1;
    tornFoil.visible = burst > 0;

    // hero tablet path
    pack.updateMatrixWorld(true);
    const local = new THREE.Vector3(HERO.x, 0.05, HERO.z);
    hero.scale.setScalar(1);
    hero.visible = true;
    if (t < T.pop[0]) {
      card.localToWorld(v.copy(local));
      hero.position.copy(v);
      hero.quaternion.copy(pack.quaternion);
    } else {
      const up = easeOutBack(seg(t, ...T.pop));
      card.localToWorld(p1.set(HERO.x, 0.05 + 0.75 * up, HERO.z));
      card.localToWorld(v.set(HERO.x, 0.8, HERO.z)); // end of pop
      const mouthY = BY + 5.8 * BS + 0.6;
      p2.set(BX, mouthY, 0);
      p3.set(BX, BY + 0.12 * BS + 0.04, 0);
      if (t < T.fly[0]) {
        hero.position.copy(p1);
        hero.rotation.set(up * 1.2, pack.rotation.y, up * 0.4);
      } else if (t < T.drop[0]) {
        const f = easeInOut(seg(t, ...T.fly));
        ctrl.set((v.x + p2.x) / 2, Math.max(v.y, p2.y) + 0.9, (v.z + p2.z) / 2);
        // quadratic bezier
        hero.position.set(
          (1 - f) * (1 - f) * v.x + 2 * (1 - f) * f * ctrl.x + f * f * p2.x,
          (1 - f) * (1 - f) * v.y + 2 * (1 - f) * f * ctrl.y + f * f * p2.y,
          (1 - f) * (1 - f) * v.z + 2 * (1 - f) * f * ctrl.z + f * f * p2.z
        );
        hero.rotation.set(1.2 + f * 4.2, pack.rotation.y + f * 1.5, 0.4 + f * 2.1);
      } else if (t < T.drop[1]) {
        const d = seg(t, ...T.drop);
        hero.position.lerpVectors(p2, p3, d * d);
        hero.rotation.set(5.4 + d * 2, 1, 2.5 + d * 1.5);
      } else {
        // resting at the bottom, fizzing & dissolving
        const dissolve = seg(t, T.fizz[0] + 0.3, T.fizz[1] - 0.4);
        hero.position.set(p3.x + Math.sin(t * 40) * 0.01 * (1 - dissolve), p3.y - 0.02 * dissolve, p3.z);
        hero.rotation.set(Math.PI * 2, 1, Math.PI * 2 + 0.06 * Math.sin(t * 30));
        hero.scale.setScalar(Math.max(0.001, 1 - dissolve * 0.98));
        hero.visible = dissolve < 1;
      }
    }

    // ripple where the tab enters the water
    const dropDist = (5.8 * BS + 0.6) - (0.12 * BS + 0.04);
    const enterU = Math.sqrt(((5.8 * BS + 0.6) - WATER_TOP * BS) / dropDist);
    const rippleT = T.drop[0] + enterU * (T.drop[1] - T.drop[0]);
    const r = seg(t, rippleT, rippleT + 1.1);
    ripple.visible = r > 0 && r < 1;
    ripple.scale.setScalar(1 + r * 5);
    ripple.material.opacity = 0.7 * (1 - r);

    // bubbles
    const waterH = WATER_TOP - 0.1;
    for (let i = 0; i < NB; i++) {
      const start = T.fizz[0] + rand(i) * (T.fizz[1] - T.fizz[0] - 0.6);
      const dur = 1.1 + rand(i, 2) * 1.2;
      const u = (t - start) / dur;
      if (u < 0 || u > 1) { dummy.scale.setScalar(0); }
      else {
        const ang = rand(i, 3) * Math.PI * 2;
        const rad = 0.06 + rand(i, 4) * 0.12 + u * 0.25 * rand(i, 5);
        dummy.position.set(Math.cos(ang) * rad + Math.sin(u * 9 + i) * 0.04, 0.12 + u * waterH, Math.sin(ang) * rad);
        dummy.scale.setScalar((0.018 + rand(i, 6) * 0.04) * (0.6 + u * 0.6));
      }
      dummy.updateMatrix();
      bubbles.setMatrixAt(i, dummy.matrix);
    }
    bubbles.instanceMatrix.needsUpdate = true;
    waterMat.uniforms.uBase.value = 0.05 + 0.05 * seg(t, T.fizz[0], T.fizz[0] + 1) * (1 - seg(t, T.fadeOut[0], T.fadeOut[1]));

    // camera
    const a = easeInOut(seg(t, T.slide[0] - 0.2, T.slide[1])), b = easeInOut(seg(t, ...T.camB)), c = easeInOut(seg(t, ...T.camC));
    camPos.lerpVectors(shot0.pos, shotA.pos, a).lerp(shotB.pos, b).lerp(shotC.pos, c);
    camLook.lerpVectors(shot0.look, shotA.look, a).lerp(shotB.look, b).lerp(shotC.look, c);
    // slow drift for life
    camPos.x += Math.sin(t * 0.5) * 0.15;
    camera.position.copy(camPos);
    camera.lookAt(camLook);

    // fade in/out
    const alpha = Math.min(seg(t, 0, 0.5), 1 - seg(t, ...T.fadeOut));
    canvas.style.opacity = opts.still ? 1 : alpha;

    const step = opts.still ? 3 : STEP_AT(t);
    steps.forEach((el, i) => el.classList.toggle("on", step === 3 || i === step));
  }

  // ----- sizing: driven only by the container's width, never by the canvas -----
  const cs = getComputedStyle(container);
  if (cs.position === "static") container.style.position = "relative";
  if (!cs.aspectRatio || cs.aspectRatio === "auto") container.style.aspectRatio = "1 / 1";
  let lastW = 0, lastH = 0;
  function resize() {
    const r = container.getBoundingClientRect();
    const w = Math.round(Math.min(r.width, 1600)), h = Math.round(Math.min(r.height, 1600));
    if (!w || !h || (w === lastW && h === lastH)) return;
    lastW = w; lastH = h;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.fov = w / h < 0.9 ? 42 : 35; // keep the action framed in tall boxes
    camera.updateProjectionMatrix();
  }

  container.prepend(canvas);
  resize();
  new ResizeObserver(() => requestAnimationFrame(resize)).observe(container);

  const fallback = container.querySelector(":scope > svg, :scope > img");
  const ready = (...cls) => { container.classList.add("h3d-ready", ...cls); if (fallback) fallback.style.display = "none"; };
  const giveUp = () => { container.classList.remove("h3d-ready"); canvas.remove(); if (fallback) fallback.style.display = ""; };

  function renderAt(t) { update(t % LOOP); renderer.render(scene, camera); }

  if (opts.still) { renderAt(3.6); ready(); return { renderAt }; }
  if (opts.capture) { renderAt(0); ready("h3d-capture"); return { renderAt, LOOP }; }

  let running = true, visible = true, last = performance.now(), clock = 0;
  canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); running = false; giveUp(); });
  new IntersectionObserver((e) => { visible = e[0].isIntersecting; }, { threshold: 0.02 }).observe(container);

  // adaptive quality: if frames are slow, lower resolution; if still slow, show a still frame
  let slowFrames = 0, sampled = 0;
  function adapt(dt) {
    if (sampled > 240) return;
    sampled++;
    if (dt > 1 / 28) slowFrames++;
    if (sampled % 60 === 0) {
      if (slowFrames > 30) {
        if (pixelRatio > 0.8) { pixelRatio = Math.max(0.75, pixelRatio - 0.5); renderer.setPixelRatio(pixelRatio); lastW = 0; resize(); }
        else { running = false; renderAt(3.6); steps.forEach((el) => el.classList.add("on")); }
      }
      slowFrames = 0;
    }
  }

  function frame(now) {
    if (!running) return;
    const dt = Math.min(0.1, (now - last) / 1000);
    last = now;
    if (visible && !document.hidden) { clock += dt; renderAt(clock); adapt(dt); }
    requestAnimationFrame(frame);
  }
  renderAt(0);
  ready();
  requestAnimationFrame(frame);
  return { renderAt, LOOP };
}

// ---------- auto start ----------
async function boot() {
  const el = document.querySelector("[data-hero3d]");
  if (!el || el.dataset.h3dBooted) return;
  el.dataset.h3dBooted = "1";
  const capture = new URLSearchParams(location.search).has("capture");
  try {
    const test = document.createElement("canvas");
    const gl = test.getContext("webgl2") || test.getContext("webgl");
    if (!gl) return; // keep the SVG
    // No graphics chip (software rendering, e.g. SwiftShader/llvmpipe, or speed-test robots):
    // the animation would hog the processor, so keep the still pack art instead.
    const info = gl.getExtension("WEBGL_debug_renderer_info");
    const gpu = String(info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER));
    const forced = new URLSearchParams(location.search).has("force3d");
    if (!forced && !capture && /swiftshader|llvmpipe|softpipe|software|basic render/i.test(gpu)) return;
    gl.getExtension("WEBGL_lose_context")?.loseContext();
    await Promise.race([
      Promise.all([
        document.fonts.load('italic 900 100px "Archivo"'),
        document.fonts.load('italic 800 50px "Archivo"'),
        document.fonts.load('600 40px "IBM Plex Mono"'),
        document.fonts.load('400 20px "IBM Plex Mono"'),
      ]),
      new Promise((r) => setTimeout(r, 2500)),
    ]).catch(() => {});
    const still = !capture && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    window.__hero3d = initHero3D(el, { still, capture });
  } catch (err) {
    console.warn("3D hero unavailable, showing static art", err);
  }
}
if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
else boot();
