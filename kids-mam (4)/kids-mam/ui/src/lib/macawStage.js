// Renders the 3D macaw with three.js and animates it: idle, listening, thinking, talking, happy, wave.
//
// Works with the bundled Mithu model AND with your own macaw. It looks for these by name
// (override any of them in /models/macaw.json):
//   bones:  jaw / lower beak, head, wings          morphs: mouth or beak-open, blink
//   clips:  Idle, Talk, Happy, Wave (any are optional; missing ones are animated in code)
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

const FIND = {
  jaw: /jaw|lower.?beak|beak.?low|mandible|mouth/i,
  head: /^head$|head/i,
  wing: /wing/i,
  mouthMorph: /mouth|beak|jaw|open|talk|viseme_?aa|^aa$/i,
  blinkMorph: /blink|eyes?.?clos/i,
  idle: /idle|breath/i,
  talk: /talk|speak/i,
  happy: /happy|hop|joy|celebrat|dance/i,
  wave: /wave|hello|greet|hi$/i,
};

async function loadConfig(url) {
  try {
    const r = await fetch(url, { cache: "no-cache" });
    return r.ok ? await r.json() : {};
  } catch {
    return {};
  }
}

export class MacawStage {
  constructor(container, { modelUrl = "/models/macaw.glb", configUrl = "/models/macaw.json", onReady, onError, onPoke } = {}) {
    this.container = container;
    this.onPoke = onPoke;
    this.state = "idle"; // idle | listening | thinking | talking
    this.mouth = 0; // 0..1 current beak opening
    this.mouthTarget = 0;
    this.pulse = 0;
    this.tilt = 0;
    this.drag = { active: false, x: 0, rot: 0, vel: 0 };
    this.clock = new THREE.Clock();
    this.disposed = false;

    this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "low-power" });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.05;
    container.appendChild(this.renderer.domElement);

    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(32, 1, 0.01, 100);
    this.scene.add(new THREE.HemisphereLight(0xfff6e5, 0x8a6a4a, 1.6));
    const key = new THREE.DirectionalLight(0xffffff, 2.2);
    key.position.set(2, 4, 5);
    this.scene.add(key);
    const rim = new THREE.DirectionalLight(0x9fd3ff, 1.2);
    rim.position.set(-3, 2, -4);
    this.scene.add(rim);

    this.pivot = new THREE.Group(); // turned by dragging
    this.scene.add(this.pivot);

    this._bindEvents();
    this._resize();
    this._load(modelUrl, configUrl).then(() => onReady?.(this.info), (e) => onError?.(e));
    this.renderer.setAnimationLoop(() => this._tick());
  }

  async _load(modelUrl, configUrl) {
    const [cfg, gltf] = await Promise.all([loadConfig(configUrl), new GLTFLoader().loadAsync(modelUrl)]);
    if (this.disposed) return;
    this.cfg = cfg;
    const model = gltf.scene;
    if (cfg.rotationY) model.rotation.y = THREE.MathUtils.degToRad(cfg.rotationY);
    this.pivot.add(model);
    this.model = model;

    // ---- find bones and morph targets
    const bones = [];
    const morphMeshes = [];
    model.traverse((o) => {
      if (o.isBone) bones.push(o);
      if (o.isMesh) {
        o.frustumCulled = false; // skinned meshes can be culled wrongly while animating
        if (o.morphTargetDictionary) morphMeshes.push(o);
      }
    });
    const bone = (name, re) => (name ? bones.find((b) => b.name === name) : bones.find((b) => re.test(b.name)));
    this.jaw = bone(cfg.jawBone, FIND.jaw);
    this.head = bone(cfg.headBone, FIND.head);
    this.wings = cfg.wingBones ? bones.filter((b) => cfg.wingBones.includes(b.name)) : bones.filter((b) => FIND.wing.test(b.name));
    this.jawAxis = new THREE.Vector3(...(cfg.jawAxis || [1, 0, 0]));
    // degrees the jaw opens; use a negative number if your model's beak closes instead of opening
    this.jawMax = THREE.MathUtils.degToRad(cfg.jawOpenDegrees ?? 45);

    const morph = (name, re) => {
      const hits = [];
      for (const m of morphMeshes) {
        for (const [k, i] of Object.entries(m.morphTargetDictionary)) {
          if (name ? k === name : re.test(k)) hits.push([m, i]);
        }
      }
      return hits;
    };
    this.mouthMorphs = morph(cfg.mouthMorph, FIND.mouthMorph).filter(([m, i]) => !FIND.blinkMorph.test(Object.keys(m.morphTargetDictionary)[i]));
    this.blinkMorphs = morph(cfg.blinkMorph, FIND.blinkMorph);
    this.base = new Map([this.jaw, this.head, ...this.wings].filter(Boolean).map((b) => [b, b.quaternion.clone()]));

    // ---- animation clips
    this.mixer = new THREE.AnimationMixer(model);
    const clip = (name, re) => (name ? gltf.animations.find((a) => a.name === name) : gltf.animations.find((a) => re.test(a.name)));
    const c = cfg.clips || {};
    this.clips = {
      idle: clip(c.idle, FIND.idle),
      talk: clip(c.talk, FIND.talk),
      happy: clip(c.happy, FIND.happy),
      wave: clip(c.wave, FIND.wave),
    };
    this.actions = {};
    for (const [k, cl] of Object.entries(this.clips)) if (cl) this.actions[k] = this.mixer.clipAction(cl);
    if (this.actions.idle) this.actions.idle.play();
    for (const k of ["happy", "wave"]) {
      if (this.actions[k]) {
        this.actions[k].setLoop(THREE.LoopOnce, 1);
        this.actions[k].clampWhenFinished = false;
      }
    }

    // ---- frame the model so any size of macaw fits the view
    model.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(model, true);
    const size = box.getSize(new THREE.Vector3());
    const center = box.getCenter(new THREE.Vector3());
    const s = cfg.scale ?? 1;
    model.scale.multiplyScalar(s);
    model.position.sub(center.multiplyScalar(s)).add(new THREE.Vector3(0, (size.y * s) / 2, 0));
    if (cfg.position) model.position.add(new THREE.Vector3(...cfg.position));
    this.height = size.y * s;
    this.baseY = model.position.y;
    this._fit();
    this._addShadow(Math.max(size.x, size.z) * s);

    this.info = {
      bones: bones.map((b) => b.name),
      clips: gltf.animations.map((a) => a.name),
      jaw: this.jaw?.name || null,
      mouthMorph: this.mouthMorphs.length > 0,
      blink: this.blinkMorphs.length > 0,
    };
    this.play("wave");
  }

  _addShadow(width) {
    const cvs = document.createElement("canvas");
    cvs.width = cvs.height = 128;
    const g = cvs.getContext("2d");
    const grad = g.createRadialGradient(64, 64, 4, 64, 64, 64);
    grad.addColorStop(0, "rgba(60,40,20,0.35)");
    grad.addColorStop(1, "rgba(60,40,20,0)");
    g.fillStyle = grad;
    g.fillRect(0, 0, 128, 128);
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(width * 1.4, width * 0.7),
      new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(cvs), transparent: true, depthWrite: false }));
    mesh.rotation.x = -Math.PI / 2;
    mesh.position.y = 0.001;
    this.pivot.add(mesh);
  }

  _fit() {
    if (!this.height) return;
    const { clientWidth: w, clientHeight: h } = this.container;
    const aspect = w / Math.max(h, 1);
    const fov = THREE.MathUtils.degToRad(this.camera.fov);
    // extra room above the head for the speech bubble (less needed on wide screens)
    const fitH = this.height * (this.cfg?.frameHeight ?? (aspect > 1.2 ? 1.38 : 1.6));
    const distH = fitH / 2 / Math.tan(fov / 2);
    const distW = (this.height * 0.95) / 2 / Math.tan(fov / 2) / Math.min(aspect, 1);
    const dist = Math.max(distH, distW);
    const lookY = this.height * (this.cfg?.lookAt ?? 0.72);
    this.camera.position.set(0, lookY + this.height * 0.05, dist);
    this.camera.lookAt(0, lookY, 0);
    this.camera.near = dist / 50;
    this.camera.far = dist * 10;
    this.camera.updateProjectionMatrix();
  }

  _resize = () => {
    const { clientWidth: w, clientHeight: h } = this.container;
    if (!w || !h) return;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    this._fit();
  };

  _bindEvents() {
    this.ro = new ResizeObserver(this._resize);
    this.ro.observe(this.container);
    const el = this.renderer.domElement;
    el.style.touchAction = "pan-y";
    let downAt = 0;
    this._down = (e) => { this.drag.active = true; this.drag.x = this.drag.sx = e.clientX; downAt = performance.now(); };
    this._move = (e) => {
      if (!this.drag.active) return;
      const dx = e.clientX - this.drag.x;
      this.drag.x = e.clientX;
      this.drag.rot = THREE.MathUtils.clamp(this.drag.rot + dx * 0.01, -1.2, 1.2);
    };
    this._up = (e) => {
      if (!this.drag.active) return;
      this.drag.active = false;
      if (performance.now() - downAt < 300 && Math.abs(e.clientX - this.drag.sx) < 8) this.onPoke?.();
    };
    el.addEventListener("pointerdown", this._down);
    window.addEventListener("pointermove", this._move);
    window.addEventListener("pointerup", this._up);
  }

  // ---------------------------------------------------------------- public API
  setState(state) {
    if (this.state === state) return;
    const prev = this.state;
    this.state = state;
    const talk = this.actions?.talk;
    if (talk) {
      if (state === "talking") talk.reset().fadeIn(0.15).play();
      else if (prev === "talking") talk.fadeOut(0.25);
    }
  }

  /** Called on each spoken word, so the beak snaps open in time with speech. */
  wordPulse() { this.pulse = 1; }

  play(name) {
    const a = this.actions?.[name];
    if (a) { a.reset().setEffectiveWeight(1).fadeIn(0.1).play(); return; }
    if (name === "happy" || name === "wave") this.hopUntil = this.clock.elapsedTime + 0.8; // code fallback
  }

  // ---------------------------------------------------------------- frame loop
  _tick() {
    if (!this.model || document.hidden) {
      this.renderer.render(this.scene, this.camera);
      return;
    }
    const dt = Math.min(this.clock.getDelta(), 0.05);
    const t = this.clock.elapsedTime;

    // reset bones we drive, then let clips write, then add our offsets on top
    for (const [b, q] of this.base) b.quaternion.copy(q);
    this.mixer.update(dt);

    // beak: talking makes a natural open/close pattern, word pulses add snaps
    const talking = this.state === "talking";
    this.pulse = Math.max(0, this.pulse - dt * 6);
    this.mouthTarget = talking ? 0.35 + 0.35 * Math.abs(Math.sin(t * 11)) * (0.6 + 0.4 * Math.sin(t * 3.7)) + this.pulse * 0.4 : 0;
    this.mouth += (Math.min(this.mouthTarget, 1) - this.mouth) * Math.min(1, dt * 18);
    const useCodeJaw = !this.actions.talk || this.pulse > 0;
    if (this.jaw && useCodeJaw) {
      this.jaw.quaternion.multiply(new THREE.Quaternion().setFromAxisAngle(this.jawAxis, this.mouth * this.jawMax));
    }
    for (const [m, i] of this.mouthMorphs) m.morphTargetInfluences[i] = this.mouth;

    // head: tilt while listening, look up while thinking, nod while talking
    const tiltTarget = this.state === "listening" ? 0.3 : this.state === "thinking" ? -0.18 : 0;
    this.tilt += (tiltTarget - this.tilt) * Math.min(1, dt * 5);
    if (this.head) {
      const nod = talking ? Math.sin(t * 5) * 0.06 : this.state === "thinking" ? -0.15 + Math.sin(t * 2) * 0.03 : 0;
      this.head.quaternion.multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(nod, 0, this.tilt)));
    }

    // wings flutter a little while listening
    if (this.state === "listening") {
      this.wings.forEach((w, i) => {
        w.quaternion.multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, (i ? 1 : -1) * Math.abs(Math.sin(t * 9)) * 0.12, 0)));
      });
    }

    // blink every few seconds
    if (this.blinkMorphs.length) {
      if (!this.nextBlink || t > this.nextBlink + 0.16) this.nextBlink = t + 2 + Math.random() * 3;
      const b = t > this.nextBlink ? Math.sin(((t - this.nextBlink) / 0.16) * Math.PI) : 0;
      for (const [m, i] of this.blinkMorphs) m.morphTargetInfluences[i] = Math.max(0, b);
    }

    // breathing bob if there is no idle clip; a small hop as the code fallback for happy/wave
    let y = this.baseY;
    if (!this.actions.idle) y += Math.sin(t * 2) * this.height * 0.006;
    if (this.hopUntil && t < this.hopUntil) y += Math.abs(Math.sin((this.hopUntil - t) * 8)) * this.height * 0.04;
    this.model.position.y = y;

    // drag to turn; springs back to face the child
    if (!this.drag.active) this.drag.rot *= 1 - Math.min(1, dt * 2.5);
    this.pivot.rotation.y = this.drag.rot + Math.sin(t * 0.5) * 0.06;

    this.renderer.render(this.scene, this.camera);
  }

  dispose() {
    this.disposed = true;
    this.renderer.setAnimationLoop(null);
    this.ro?.disconnect();
    this.renderer.domElement.removeEventListener("pointerdown", this._down);
    window.removeEventListener("pointermove", this._move);
    window.removeEventListener("pointerup", this._up);
    this.scene.traverse((o) => {
      o.geometry?.dispose();
      const mats = Array.isArray(o.material) ? o.material : o.material ? [o.material] : [];
      mats.forEach((m) => { m.map?.dispose(); m.dispose(); });
    });
    this.renderer.dispose();
    this.renderer.domElement.remove();
  }
}
