// Renders the SeaSurge pack as a stylised, sunny 3D prop for AI video reference images.
// Bundled and run by scripts/pack-reference.js; not shipped to the site.
import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";

const AQUA = "#3df5d0", FLARE = "#ff6a3d", NAVY = "#0b2a37", INK = "#06202b", SALT = "#f4f1ea";

function drawLabel(g, w, h) {
  g.fillStyle = NAVY; g.fillRect(0, 0, w, h);
  g.fillStyle = AQUA; g.fillRect(0, 0, 22, h);
  // racing stripes: aqua, aqua, flare orange
  g.save(); g.translate(w * 0.78, 0); g.transform(1, 0, -0.26, 1, 0, 0);
  g.fillStyle = AQUA; g.fillRect(0, 0, 64, h); g.fillRect(92, 0, 36, h);
  g.fillStyle = FLARE; g.fillRect(150, 0, 30, h);
  g.restore();
  // stats row
  const stat = (x, big, unit, small) => {
    g.fillStyle = "#fff"; g.font = '600 58px "IBM Plex Mono", monospace'; g.fillText(big, x, 112);
    const bw = g.measureText(big).width;
    g.font = '600 28px "IBM Plex Mono", monospace'; g.fillText(unit, x + bw + 4, 112);
    g.fillStyle = "#a9c0c6"; g.font = '500 22px "IBM Plex Mono", monospace'; g.fillText(small, x, 150);
  };
  stat(62, "250", "MG", "SEA SALT SODIUM"); stat(326, "100", "MG", "POTASSIUM"); stat(560, "0", "G", "SUGAR");
  g.fillStyle = "#24505f"; g.fillRect(300, 66, 2, 92); g.fillRect(534, 66, 2, 92);
  // wordmark + crest
  g.fillStyle = SALT; g.font = 'italic 300 90px "Archivo", sans-serif';
  g.fillText("SEA", 56, 352);
  const sw = g.measureText("SEA").width;
  g.font = 'italic 900 90px "Archivo", sans-serif';
  g.fillText("SURGE", 56 + sw, 352);
  const lw = 56 + sw + g.measureText("SURGE").width + 8;
  g.fillStyle = AQUA; g.beginPath();
  g.moveTo(lw, 352); g.bezierCurveTo(lw + 12, 296, lw + 44, 257, lw + 80, 238);
  g.bezierCurveTo(lw + 60, 264, lw + 48, 296, lw + 41, 352); g.closePath(); g.fill();
  // banner
  g.save(); g.translate(64, 410); g.transform(1, 0, -0.21, 1, 0, 0);
  g.fillStyle = AQUA; g.fillRect(0, 0, 570, 84);
  g.fillStyle = INK; g.font = 'italic 800 52px "Archivo", sans-serif';
  g.textAlign = "center"; g.fillText("ELECTROLYTE TABS", 292, 62);
  g.restore(); g.textAlign = "left";
  g.fillStyle = "#b8c6c8"; g.font = '500 25px "IBM Plex Mono", monospace';
  g.fillText("10 TABS · 1 TAB PER 500ML", 66, 552);
}

function tabletGeometry(r = 0.17, h = 0.075) {
  const pts = [new THREE.Vector2(0, -h / 2)];
  for (let i = 0; i <= 10; i++) {
    const a = -Math.PI / 2 + (Math.PI * i) / 10;
    pts.push(new THREE.Vector2(r - h / 2 + Math.cos(a) * (h / 2), Math.sin(a) * (h / 2)));
  }
  pts.push(new THREE.Vector2(0, h / 2));
  return new THREE.LatheGeometry(pts, 48);
}

export function render(canvas, { open, transparent, fov }) {
  const W = canvas.width, H = canvas.height;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.setClearColor(0x000000, 0);

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.6;

  // sunny lighting: warm sun, sky-blue fill, warm bounce
  scene.add(new THREE.HemisphereLight(0xbfe6ff, 0xffd9a8, 1.1));
  const sun = new THREE.DirectionalLight(0xfff0d2, 3.4);
  sun.position.set(-5, 10, 6);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 30 });
  sun.shadow.radius = 8; sun.shadow.bias = -0.0004;
  scene.add(sun);
  const rim = new THREE.DirectionalLight(0xffc98a, 2.2); rim.position.set(6, 3, -5); scene.add(rim);
  const aquaKick = new THREE.PointLight(0x3df5d0, 2.5, 8, 2); aquaKick.position.set(2.5, 1.2, 2.4); scene.add(aquaKick);

  if (!transparent) {
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ opacity: 0.32, color: 0x7a4a1a }));
    ground.rotation.x = -Math.PI / 2; ground.position.y = -0.3; ground.receiveShadow = true;
    scene.add(ground);
  }

  const pack = new THREE.Group(); scene.add(pack);
  const SW = 3.2, SH = 0.5, SD = 1.9;
  const labelCanvas = document.createElement("canvas"); labelCanvas.width = 1024; labelCanvas.height = 608;
  drawLabel(labelCanvas.getContext("2d"), 1024, 608);
  const labelTex = new THREE.CanvasTexture(labelCanvas);
  labelTex.colorSpace = THREE.SRGBColorSpace; labelTex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  // soft-toy look: rounded body, light clearcoat
  const body = new THREE.MeshPhysicalMaterial({ color: 0x082230, roughness: 0.4, clearcoat: 0.8, clearcoatRoughness: 0.2 });
  const lid = new THREE.MeshBasicMaterial({ map: labelTex, toneMapped: false });
  const shell = new THREE.Mesh(new RoundedBoxGeometry(SW, SH, SD, 6, 0.14), body);
  shell.castShadow = true; shell.receiveShadow = true; pack.add(shell);
  const top = new THREE.Mesh(new THREE.PlaneGeometry(SW - 0.2, SD - 0.2), lid);
  top.rotation.x = -Math.PI / 2; top.position.y = SH / 2 + 0.002; pack.add(top);
  // aqua lip on the open end, orange pull-tab
  const lip = new THREE.Mesh(new RoundedBoxGeometry(0.08, SH * 0.72, SD * 0.9, 3, 0.03), new THREE.MeshStandardMaterial({ color: AQUA, roughness: 0.35, emissive: 0x0a3a32 }));
  lip.position.x = SW / 2 - 0.01; pack.add(lip);

  // blister card
  const card = new THREE.Group(); card.position.y = -0.04; pack.add(card);
  const foil = new THREE.MeshStandardMaterial({ color: 0xaeb9c0, metalness: 0.6, roughness: 0.32 });
  const plate = new THREE.Mesh(new RoundedBoxGeometry(3.0, 0.04, 1.6, 2, 0.02), foil);
  plate.castShadow = true; plate.receiveShadow = true; card.add(plate);
  const domeGeo = new THREE.SphereGeometry(0.22, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2);
  const domeMat = new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.35, roughness: 0.03, clearcoat: 1, depthWrite: false });
  const tabGeo = tabletGeometry(), tabMat = new THREE.MeshStandardMaterial({ color: 0xfbfbf8, roughness: 0.55 });
  const groove = new THREE.BoxGeometry(0.2, 0.008, 0.018), grooveMat = new THREE.MeshStandardMaterial({ color: 0xc5cacd });
  const tablet = () => { const g = new THREE.Group(); const b = new THREE.Mesh(tabGeo, tabMat); b.castShadow = true; const s = new THREE.Mesh(groove, grooveMat); s.position.y = 0.036; g.add(b, s); return g; };
  for (const x of [-1.1, -0.55, 0, 0.55, 1.1]) for (const z of [-0.4, 0.4]) {
    const popped = x === 1.1 && z === 0.4;
    if (popped) {
      const torn = new THREE.Mesh(new THREE.RingGeometry(0.05, 0.22, 24), new THREE.MeshStandardMaterial({ color: 0x9aa6ae, metalness: 0.7, roughness: 0.5, side: THREE.DoubleSide }));
      torn.rotation.x = -Math.PI / 2; torn.position.set(x, 0.022, z); card.add(torn); continue;
    }
    const d = new THREE.Mesh(domeGeo, domeMat); d.scale.y = 0.55; d.position.set(x, 0.02, z); d.renderOrder = 2; card.add(d);
    const t = tablet(); t.position.set(x, 0.06, z); card.add(t);
  }
  card.position.x = open ? 2.0 : 0;
  card.visible = open;

  if (open) { // one loose tab on the "table"
    const loose = tablet(); loose.position.set(2.6, -0.26, 1.15); loose.rotation.set(0.1, 0.4, 0.05); scene.add(loose);
  }

  pack.rotation.y = -0.22;
  pack.position.x = open ? -1.0 : 0;
  const cam = new THREE.PerspectiveCamera(fov || (open ? 30 : 26), W / H, 0.1, 100);
  cam.position.set(open ? 0.3 : 0, 7.2, 6.0);
  cam.lookAt(open ? 0.35 : 0, -0.1, 0.15);
  renderer.render(scene, cam);
}
window.renderPack = render;
