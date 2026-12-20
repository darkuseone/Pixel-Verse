// gl3d page: a three.js renderer driven from Python (engine/gl3d.py) through server.cjs.
// window.GL.scene(spec)  — build the static world once
// window.GL.frame(spec)  — camera + moving meshes + blob shadows → base64 of [colour RGBA | info RGBA] (W*H*4 each, bottom-up)
//   info: R,G = surface id (16 bit), B,A = linear view depth (16 bit, 0..DMAX metres), 0 = sky
import * as THREE from 'http://gl.local/three.module.min.js';

const DMAX = 80.0;
let R, SC, CAM, W, H, INFO, INFO_RT = null, GROUPS = [], DYN = {}, BLOBS = [], TEXCACHE = {}, KEY = null, HEMI = null, PL = [], SPOT = null;

function b64ToF32(s) { const b = atob(s); const u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return new Float32Array(u.buffer); }
function toB64(u8) { let s = ''; const C = 0x8000; for (let i = 0; i < u8.length; i += C) s += String.fromCharCode.apply(null, u8.subarray(i, i + C)); return btoa(s); }

function texture(id, png, repeat) {
  if (TEXCACHE[id]) return TEXCACHE[id];
  const img = new Image(); img.src = 'data:image/png;base64,' + png;
  const t = new THREE.Texture(img);
  t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestMipmapLinearFilter; t.generateMipmaps = true;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.flipY = false;
  t.anisotropy = 4;
  TEXCACHE[id] = { t, img };
  return TEXCACHE[id];
}

function buildGroup(g, cfg) {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(b64ToF32(g.pos), 3));
  geo.setAttribute('color', new THREE.BufferAttribute(b64ToF32(g.col), 3));
  geo.setAttribute('uv', new THREE.BufferAttribute(b64ToF32(g.uv), 2));
  geo.setAttribute('sid', new THREE.BufferAttribute(b64ToF32(g.sid), 1));
  geo.computeVertexNormals();
  const mp = { vertexColors: true, side: THREE.FrontSide, shadowSide: THREE.DoubleSide };
  if (g.tex) { mp.map = texture(g.tex, g.png).t; if (g.alpha) mp.alphaTest = 0.5; }
  let mat;
  if (g.emis) { mp.color = new THREE.Color(g.emis, g.emis, g.emis); mat = new THREE.MeshBasicMaterial(mp); }   // self-lit: flames, bulbs, screens
  else mat = cfg.pbr ? new THREE.MeshStandardMaterial(Object.assign(mp, { roughness: 0.85, metalness: 0.0 }))
                     : new THREE.MeshLambertMaterial(mp);
  const m = new THREE.Mesh(geo, mat);
  m.castShadow = !!g.cast && !g.emis; m.receiveShadow = !g.emis;
  return m;
}

const infoMat = new THREE.ShaderMaterial({
  uniforms: { dmax: { value: DMAX }, map: { value: null }, useMap: { value: 0 } },
  vertexShader: `attribute float sid; varying float vSid; varying float vZ; varying vec2 vUv;
    void main(){ vSid = sid; vUv = uv; vec4 mv = modelViewMatrix * vec4(position,1.0); vZ = -mv.z; gl_Position = projectionMatrix * mv; }`,
  fragmentShader: `uniform float dmax; uniform sampler2D map; uniform int useMap; varying float vSid; varying float vZ; varying vec2 vUv;
    void main(){ if (useMap == 1 && texture2D(map, vUv).a < 0.5) discard;
      float s = floor(vSid + 0.5); float hi = floor(s / 256.0); float lo = s - hi * 256.0;
      float d = clamp(vZ / dmax, 0.0, 1.0) * 65535.0; float dh = floor(d / 256.0); float dl = floor(d - dh * 256.0);
      gl_FragColor = vec4(hi / 255.0, lo / 255.0, dh / 255.0, dl / 255.0); }`,
  side: THREE.FrontSide,
});

function setInfo(on) {
  // swap every mesh to the info shader (keeping alpha-tested textures) or back
  SC.traverse(o => {
    if (!o.isMesh) return;
    if (o.userData.blob) { o.visible = !on; return; }
    if (on) {
      if (!o.userData.mat) o.userData.mat = o.material;
      if (o.material.map && o.material.alphaTest > 0) {
        if (!o.userData.imat) { o.userData.imat = infoMat.clone(); o.userData.imat.uniforms.map.value = o.material.map; o.userData.imat.uniforms.useMap.value = 1; }
        o.material = o.userData.imat;
      } else o.material = infoMat;
    } else if (o.userData.mat) o.material = o.userData.mat;
  });
}

window.GL = {
  async scene(spec) {
    W = spec.W; H = spec.H;
    const cv = document.getElementById('c'); cv.width = W; cv.height = H;
    R = new THREE.WebGLRenderer({ canvas: cv, antialias: !!spec.aa, alpha: true, premultipliedAlpha: false, preserveDrawingBuffer: true });
    R.setPixelRatio(1); R.setSize(W, H, false);
    // with MSAA the canvas blends edge pixels, so ids/depth go to their own non-multisampled target (exact per pixel)
    if (spec.aa) INFO_RT = new THREE.WebGLRenderTarget(W, H, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter,
                                                             type: THREE.UnsignedByteType, depthBuffer: true, samples: 0 });
    R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
    R.toneMapping = spec.tone === 'none' ? THREE.NoToneMapping : THREE.ACESFilmicToneMapping;
    R.toneMappingExposure = spec.exposure || 1.0;
    SC = new THREE.Scene();
    SC.background = new THREE.Color(spec.sky[0] / 255, spec.sky[1] / 255, spec.sky[2] / 255);
    if (spec.fog) SC.fog = new THREE.Fog(new THREE.Color(spec.fog[0] / 255, spec.fog[1] / 255, spec.fog[2] / 255), spec.fog[3], spec.fog[4]);
    const L = spec.light;
    HEMI = new THREE.HemisphereLight(new THREE.Color(...L.hemi[0]), new THREE.Color(...L.hemi[1]), L.hemi[2]); SC.add(HEMI);
    if (L.amb) SC.add(new THREE.AmbientLight(new THREE.Color(...L.amb[0]), L.amb[1]));
    const k = L.key;
    if (k.type === 'sun') {
      KEY = new THREE.DirectionalLight(new THREE.Color(...k.color), k.intensity);
      KEY.position.set(...k.pos); KEY.target.position.set(...k.target); SC.add(KEY.target);
      const c = KEY.shadow.camera; c.left = -k.size; c.right = k.size; c.top = k.size; c.bottom = -k.size; c.near = 0.1; c.far = k.far || 60;
    } else {
      KEY = new THREE.SpotLight(new THREE.Color(...k.color), k.intensity, k.distance || 0, k.angle || 1.1, k.penumbra ?? 0.6, k.decay ?? 1.2);
      KEY.position.set(...k.pos); KEY.target.position.set(...k.target); SC.add(KEY.target);
      KEY.shadow.camera.near = 0.1; KEY.shadow.camera.far = k.far || 30;
    }
    KEY.castShadow = true; KEY.shadow.mapSize.set(k.map || 2048, k.map || 2048); KEY.shadow.bias = k.bias ?? -0.0006;
    KEY.shadow.normalBias = k.nbias ?? 0.02; KEY.shadow.radius = k.radius ?? 3;
    SC.add(KEY);
    if (L.fill) { const f = new THREE.DirectionalLight(new THREE.Color(...L.fill.color), L.fill.intensity); f.position.set(...L.fill.pos); SC.add(f); }
    for (const p of (L.points || [])) {
      const pl = new THREE.PointLight(new THREE.Color(...p.color), p.intensity, p.distance, p.decay ?? 1.5);
      pl.position.set(...p.pos); if (p.shadow) { pl.castShadow = true; pl.shadow.mapSize.set(512, 512); pl.shadow.bias = -0.002; pl.shadow.radius = 4; } SC.add(pl); PL.push(pl);
    }
    SPOT = new THREE.SpotLight(0xffffff, 0, 8, 0.45, 0.5, 1.2); SPOT.castShadow = true; SPOT.shadow.mapSize.set(512, 512); SC.add(SPOT); SC.add(SPOT.target);
    for (const g of spec.groups) { const m = buildGroup(g, spec); SC.add(m); GROUPS.push(m); }
    await Promise.all(Object.values(TEXCACHE).map(o => o.img.decode().then(() => { o.t.needsUpdate = true; })));
    CAM = new THREE.PerspectiveCamera(50, W / H, 0.05, 200);
    const blobMat = new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.38, depthWrite: false });
    const blobTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d');
      const gr = x.createRadialGradient(32, 32, 2, 32, 32, 31); gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
      x.fillStyle = gr; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
    blobMat.alphaMap = blobTex; blobMat.polygonOffset = true; blobMat.polygonOffsetFactor = -2;
    for (let i = 0; i < 16; i++) { const b = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), blobMat); b.visible = false; b.userData.blob = true; b.renderOrder = 1; SC.add(b); BLOBS.push(b); }
    return { tris: spec.groups.reduce((a, g) => a + g.n, 0), groups: spec.groups.length };
  },

  async dyn(spec) {   // register a moving mesh once: spec.key, groups
    const grp = new THREE.Group();
    for (const g of spec.groups) grp.add(buildGroup(g, spec));
    await Promise.all(Object.values(TEXCACHE).map(o => o.img.complete ? null : o.img.decode().then(() => { o.t.needsUpdate = true; })));
    grp.visible = false; SC.add(grp); DYN[spec.key] = grp;
    return 1;
  },

  frame(f) {
    CAM.position.set(...f.pos); CAM.up.set(...f.up); CAM.lookAt(...f.target); CAM.fov = f.fov; CAM.updateProjectionMatrix();
    for (const k in DYN) DYN[k].visible = false;
    for (const d of f.dyn) { const g = DYN[d.key]; if (!g) continue; g.visible = true; g.position.set(...d.off); }
    BLOBS.forEach((b, i) => { const s = f.blobs[i]; b.visible = !!s; if (s) { b.position.set(s[0], s[1] + 0.004, s[2]); b.scale.set(s[3] * 2, 1, s[4] * 2); } });
    const L = f.L || {};
    if (L.points) L.points.forEach((v, i) => { if (!PL[i] || v === null) return;
      if (typeof v === 'number') PL[i].intensity = v;
      else { if (v.intensity !== undefined) PL[i].intensity = v.intensity; if (v.pos) PL[i].position.set(...v.pos); if (v.color) PL[i].color.setRGB(...v.color); } });
    if (L.key !== undefined && L.key !== null) KEY.intensity = L.key;
    if (L.hemi !== undefined && L.hemi !== null) HEMI.intensity = L.hemi;
    if (L.spot) { SPOT.position.set(...L.spot.pos); SPOT.target.position.set(...L.spot.target); SPOT.intensity = L.spot.intensity;
                  SPOT.color.setRGB(...(L.spot.color || [1, 0.95, 0.85])); SPOT.angle = L.spot.angle || 0.45; } else SPOT.intensity = 0;
    const gl = R.getContext();
    R.render(SC, CAM);
    const col = new Uint8Array(W * H * 4); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, col);
    const bg = SC.background, fog = SC.fog; SC.background = null; SC.fog = null;
    setInfo(true); R.setClearColor(0x000000, 0); const tm = R.toneMapping; R.toneMapping = THREE.NoToneMapping;
    const sh = R.shadowMap.autoUpdate; R.shadowMap.autoUpdate = false;
    const inf = new Uint8Array(W * H * 4);
    if (INFO_RT) { R.setRenderTarget(INFO_RT); R.clear(); R.render(SC, CAM); R.readRenderTargetPixels(INFO_RT, 0, 0, W, H, inf); R.setRenderTarget(null); }
    else { R.render(SC, CAM); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, inf); }
    setInfo(false); SC.background = bg; SC.fog = fog; R.toneMapping = tm; R.shadowMap.autoUpdate = sh;
    const all = new Uint8Array(W * H * 8); all.set(col, 0); all.set(inf, W * H * 4);
    return toB64(all);
  },
};
window.GL_READY = true;
