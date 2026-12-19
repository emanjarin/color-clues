'use strict';
const $ = id => document.getElementById(id);

/* ---------- Colors. Class order must match tools/survey.py ---------- */
const CLASSES = ['red','orange','yellow','lime','green','olive','teal','blue','violet','pink','brown','gray','white','black','beige'];
const COLORS = {
  red:    {sw: '#c8202a', rival: {pink: .7}},
  orange: {sw: '#f07a12'},
  yellow: {sw: '#f5d916'},
  lime:   {sw: '#b4e626', rival: {green: .5}},
  green:  {sw: '#23933f', of: ['green', 'lime', 'olive'], rival: {teal: .5}}, // every green; people call dark teal "green" too
  olive:  {sw: '#6b7028', rival: {green: .5, gray: .3}},
  teal:   {sw: '#149a96'},
  blue:   {sw: '#2450c8', rival: {violet: 2, gray: 1.5, white: 1.5}},
  violet: {sw: '#7b3fb5', rival: {pink: 1.5, blue: .5, gray: 1.5, white: 1.5}},
  pink:   {sw: '#f07fb4', rival: {red: 1.5, brown: 1.5}},
  brown:  {sw: '#774a26', rival: {orange: 2}},
  gray:   {sw: '#858585'}
};
const DEFAULT = ['red', 'green'], MAX = 4;
const GRAY_WEIGHT = 0.6; // gray competes at 60 %, which recovers grayish greens (tools/bench.py)

/* ---------- Saved state ---------- */
const S = {buttons: DEFAULT.slice(), mode: 'red', tol: 50, seen: false};
try {
  const s = JSON.parse(localStorage.getItem('colorclues') || '{}');
  const b = Array.isArray(s.buttons) ? s.buttons.filter(k => Object.prototype.hasOwnProperty.call(COLORS, k)).slice(0, MAX) : [];
  if (b.length) S.buttons = b;
  if (s.mode === 'normal' || S.buttons.includes(s.mode)) S.mode = s.mode; else S.mode = S.buttons[0];
  if (s.tol >= 0 && s.tol <= 100) S.tol = +s.tol;
  S.seen = !!s.seen;
} catch (e) {}
const save = () => { try { localStorage.setItem('colorclues', JSON.stringify(S)); } catch (e) {} };

/* ---------- Camera screen ---------- */
const v = $('v'), cv = $('c');
let paused = false, P = null, mix = null;

function setMode(m) {
  S.mode = m;
  $('top').textContent = m === 'normal' ? T.point : T.showing(T.words[m]);
  for (const b of $('modes').children) b.setAttribute('aria-pressed', b.dataset.m === m);
  $('sens').classList.toggle('off', m === 'normal'); $('spot').hidden = m !== 'normal'; mix = null;
  buildTable(); save();
}
function drawModes() {
  const box = $('modes'); box.textContent = '';
  for (const m of S.buttons.concat('normal')) {
    const b = document.createElement('button'); b.type = 'button'; b.dataset.m = m;
    if (m !== 'normal') { const i = document.createElement('i'); i.style.background = COLORS[m].sw; b.append(i); }
    b.append(m === 'normal' ? T.colorName : T.colors[m]);
    b.onclick = () => setMode(m); box.append(b);
  }
  box.dataset.n = S.buttons.length + 1;
  setMode(S.mode === 'normal' || S.buttons.includes(S.mode) ? S.mode : S.buttons[0]);
}
function setPaused(p) { paused = p; $('paused').style.display = p ? 'block' : 'none'; if (!p) v.play().catch(() => {}); }
/* Fix light: the person taps something white and its tint is taken out. Forgotten when the app closes. */
let picking = false;
function hint(text) { const h = $('hint'); h.textContent = text; h.hidden = !text; }
function setLight(g) { light = g; $('light').textContent = g ? T.undoLight : T.fixLight; buildTable(); }
$('light').onclick = () => {
  if (picking) { picking = false; hint(''); $('light').textContent = T.fixLight; return; }
  if (light) return setLight(null);
  if (paused) setPaused(false);
  picking = true; hint(T.tapWhite); $('light').textContent = T.cancel;
};
function pickWhite(e) {
  if (!v.videoWidth) return;
  const w = cv.clientWidth, h = cv.clientHeight, ca = w / h, va = v.videoWidth / v.videoHeight;
  const x = .5 + (e.clientX / w - .5) * (va > ca ? ca / va : 1), y = .5 + (e.clientY / h - .5) * (va > ca ? 1 : va / ca);
  const size = Math.round(Math.min(v.videoWidth, v.videoHeight) * .04), c = document.createElement('canvas'); c.width = c.height = 8;
  const g = c.getContext('2d'); g.drawImage(v, x * v.videoWidth - size / 2, y * v.videoHeight - size / 2, size, size, 0, 0, 8, 8);
  const d = g.getImageData(0, 0, 8, 8).data, m = [0, 0, 0];
  for (let i = 0; i < 256; i++) if (i % 4 < 3) m[i % 4] += lin(d[i] / 255) / 64;
  const s = m.map(enc), top = Math.max(...s);
  if (top < .35 || chroma(...s) > .12) return hint(T.notWhite);
  if (Math.min(...s) > .98) return hint(T.tooBright);
  const mean = (m[0] + m[1] + m[2]) / 3; picking = false; hint(''); setLight(m.map(k => mean / k));
}
cv.onclick = e => picking ? pickWhite(e) : setPaused(!paused);
$('tol').value = S.tol;
$('tol').oninput = () => { S.tol = +$('tol').value; save(); };
$('customize').onclick = () => show('home');

function fail(text) { $('msg').firstElementChild.textContent = text; $('msg').style.display = 'flex'; }
$('retry').onclick = () => { $('msg').style.display = 'none'; start(); };

/* Slider: left 0.7 (only sure matches), middle 0.4, right 0.28 (near neighbors too). Same numbers in tools/model.py */
const threshold = t => t < 50 ? 0.7 - t / 50 * 0.3 : 0.4 - (t - 50) / 50 * 0.12;

/* ---------- Rendering ---------- */
const N = 32, gl = cv.getContext('webgl', {antialias: false, alpha: false});
const VS = `attribute vec2 p;varying vec2 uv;uniform vec2 sc;uniform float flip;
void main(){uv=(vec2(p.x,p.y*flip)*sc)*0.5+0.5;gl_Position=vec4(p,0.,1.);}`;
const HEAD = `
#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
varying vec2 uv;uniform sampler2D t;uniform float th;uniform vec2 tx;`;
/* Pass 1, half size: does this spot belong to the chosen color? */
const FS_MASK = HEAD + `uniform sampler2D lut;
float score(vec3 c){ /* the table is ${N} slices of red, side by side: x = blue, y = green */
vec3 q=clamp(c,0.,1.)*${N - 1}.;float a=floor(q.r),b=min(a+1.,${N - 1}.);float y=(q.g+.5)/${N}.;
return mix(texture2D(lut,vec2((a*${N}.+q.b+.5)/${N * N}.,y)).r,texture2D(lut,vec2((b*${N}.+q.b+.5)/${N * N}.,y)).r,q.r-a);}
void main(){ /* average a few neighbors first: camera noise is mostly in the color */
vec3 m=(texture2D(t,uv).rgb*2.+texture2D(t,uv+tx*vec2(1.5,.5)).rgb+texture2D(t,uv+tx*vec2(-.5,1.5)).rgb+texture2D(t,uv+tx*vec2(-1.5,-.5)).rgb+texture2D(t,uv+tx*vec2(.5,-1.5)).rgb)/6.;
gl_FragColor=vec4(vec3(smoothstep(th-.06,th+.06,score(m))*smoothstep(.05,.12,max(m.r,max(m.g,m.b)))),1.);}`;
/* Pass 2, full size: gray picture, stripes where most of the neighborhood belongs. Fills gaps and drops thin edges. */
const FS = HEAD + `uniform sampler2D mask;uniform int on;uniform float tm,px;
vec3 hsv(vec3 c){vec4 K=vec4(0.,-1./3.,2./3.,-1.);vec4 p=mix(vec4(c.bg,K.wz),vec4(c.gb,K.xy),step(c.b,c.g));
vec4 q=mix(vec4(p.xyw,c.r),vec4(c.r,p.yzx),step(p.x,c.r));float d=q.x-min(q.w,q.y);float e=1e-5;
return vec3(abs(q.z+(q.w-q.y)/(6.*d+e)),d/(q.x+e),q.x);}
vec3 rgb(vec3 c){vec3 p=abs(fract(c.xxx+vec3(1.,2./3.,1./3.))*6.-3.);return c.z*mix(vec3(1.),clamp(p-1.,0.,1.),c.y);}
float at(float x,float y){return texture2D(mask,uv+tx*vec2(x,y)).r;}
void main(){vec3 c=texture2D(t,uv).rgb;if(on==0){gl_FragColor=vec4(c,1.);return;}
float k=(at(0.,0.)*2.+at(3.,0.)+at(-3.,0.)+at(0.,3.)+at(0.,-3.)+at(5.,5.)+at(-5.,5.)+at(5.,-5.)+at(-5.,-5.)+at(7.,0.)+at(-7.,0.)+at(0.,7.)+at(0.,-7.))/14.;
k=smoothstep(.36,.54,k);
float g=dot(c,vec3(.299,.587,.114))*.6;vec3 h=hsv(c);
vec3 hi=rgb(vec3(h.x,h.y<.12?h.y:min(1.,h.y*1.35+.1),max(h.z,.55)));
float s=step(.5,fract((gl_FragCoord.x+gl_FragCoord.y)/(26.*px)+tm*.6));
gl_FragColor=vec4(mix(vec3(g),mix(hi,vec3(1.),s*.55),k),1.);}`;
let U = null, M = null, masks = null, ready = false;

function initGL() {
  const sh = (type, src) => {
    const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(s));
    return s;
  };
  const program = (fs, names) => {
    const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, fs));
    gl.bindAttribLocation(pr, 0, 'p'); gl.linkProgram(pr); gl.useProgram(pr);
    const u = {pr}; for (const n of names) u[n] = gl.getUniformLocation(pr, n); return u;
  };
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const tex = unit => {
    const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return t;
  };
  tex(0); tex(1); // camera, color table
  const target = unit => ({tex: tex(unit), fb: gl.createFramebuffer(), w: 0, h: 0, unit});
  masks = {full: target(2), tiny: target(3), spot: target(4)};
  M = program(FS_MASK, ['sc', 'flip', 'th', 'tx', 't', 'lut']); gl.uniform1i(M.t, 0); gl.uniform1i(M.lut, 1); gl.uniform2f(M.sc, 1, 1); gl.uniform1f(M.flip, 1);
  U = program(FS, ['sc', 'flip', 'on', 'tm', 'px', 'tx', 't', 'mask']); gl.uniform1i(U.t, 0); gl.uniform1i(U.mask, 2); gl.uniform1f(U.flip, -1);
  gl.activeTexture(gl.TEXTURE0); ready = false;
  buildTable();
}
/* How colorful an sRGB value is (OKLab chroma). Below about 0.02 it is gray for any practical purpose. */
const lin = x => x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4, enc = x => x <= .0031308 ? 12.92 * x : 1.055 * x ** (1 / 2.4) - .055;
function chroma(r, g, b) {
  [r, g, b] = [r, g, b].map(lin);
  const l = Math.cbrt(.4122214708 * r + .5363325363 * g + .0514459929 * b), m = Math.cbrt(.2119034982 * r + .6806995451 * g + .1073969566 * b), s = Math.cbrt(.0883024619 * r + .2817188376 * g + .6299787005 * b);
  return Math.hypot(1.9779984951 * l - 2.4285922050 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .8086757660 * s);
}
/* One byte per grid color: how much it belongs to the chosen button, against its strongest rival */
function scoreTable(key) {
  const own = COLORS[key].of || [key], n3 = N * N * N, out = new Uint8Array(n3), rival = COLORS[key].rival || {};
  const weight = CLASSES.map(c => rival[c] || (c === 'gray' ? GRAY_WEIGHT : 1));
  for (let i = 0; i < n3; i++) {
    let t = 0, o = 0;
    for (let c = 0; c < CLASSES.length; c++) {
      const p = P[c * n3 + i];
      if (own.includes(CLASSES[c])) t += p; else o = Math.max(o, p * weight[c]);
    }
    let gate = 1;
    if (key !== 'gray') { const x = Math.min(1, Math.max(0, (chroma((i >> 10) / 31, (i >> 5 & 31) / 31, (i & 31) / 31) - .015) / .015)); gate = x * x * (3 - 2 * x); }
    out[i] = Math.round(255 * gate * t / (t + o + 1e-6));
  }
  return out;
}
/* Same table as seen under the fixed light: each camera color looks up its corrected color */
let light = null; // per-channel gain from something white, or null
function relight(s) {
  if (!light) return s;
  const out = new Uint8Array(s.length), axis = light.map(g => Array.from({length: N}, (_, i) => {
    const x = Math.min(1, enc(lin(i / (N - 1)) * g)) * (N - 1), a = Math.min(N - 2, Math.floor(x)); return [a, x - a];
  }));
  for (let r = 0, i = 0; r < N; r++) for (let g = 0; g < N; g++) for (let b = 0; b < N; b++, i++) {
    const [ra, rf] = axis[0][r], [ga, gf] = axis[1][g], [ba, bf] = axis[2][b]; let t = 0;
    for (let k = 0; k < 8; k++) {
      const x = k >> 2, y = k >> 1 & 1, z = k & 1;
      t += (x ? rf : 1 - rf) * (y ? gf : 1 - gf) * (z ? bf : 1 - bf) * s[((ra + x) * N + ga + y) * N + ba + z];
    }
    out[i] = Math.round(t);
  }
  return out;
}
function buildTable() {
  if (!P || !U || S.mode === 'normal') return;
  const s = relight(scoreTable(S.mode)), img = new Uint8Array(N * N * N);
  for (let r = 0; r < N; r++) for (let g = 0; g < N; g++) for (let b = 0; b < N; b++) img[g * N * N + r * N + b] = s[(r * N + g) * N + b];
  gl.activeTexture(gl.TEXTURE1); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, N * N, N, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, img);
  gl.activeTexture(gl.TEXTURE0);
}
function into(m, w, h) {
  gl.bindFramebuffer(gl.FRAMEBUFFER, m.fb);
  if (m.w !== w || m.h !== h) {
    gl.activeTexture(gl.TEXTURE0 + m.unit); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); gl.activeTexture(gl.TEXTURE0);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, m.tex, 0); m.w = w; m.h = h;
  }
  gl.viewport(0, 0, w, h);
}
function drawMask(m, w, h) {
  into(m, w, h); gl.useProgram(M.pr); gl.uniform1f(M.th, threshold(S.tol)); gl.uniform2f(M.tx, 1 / v.videoWidth, 1 / v.videoHeight);
  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
}
/* Color name: the spot in the circle, a few times a second. Weights checked with test/names.py against what a volunteer called each pencil */
const NAME_WEIGHT = {gray: .6, teal: .6, violet: 1.3, orange: 1.25};
const DARK_LIGHT = { // darker than the first is "dark", lighter than the second is "light" (OKLab lightness)
  red: [.42, 2], orange: [.58, .84], yellow: [.72, .95], lime: [0, 2], green: [.48, .74], olive: [.38, .66], teal: [.45, .78], blue: [.42, .68],
  violet: [.38, .66], pink: [.58, .82], brown: [.42, .62], gray: [.45, .76], white: [0, 2], black: [0, 2], beige: [.66, 2]
};
/* RGBA bytes -> {p: chance of each class, L: lightness} */
function readSpot(px) {
  const p = new Float32Array(CLASSES.length), rgb = [0, 0, 0], n = px.length / 4, n3 = N * N * N;
  for (let i = 0; i < px.length; i += 4) {
    const q = [0, 1, 2].map(k => { let l = lin(px[i + k] / 255); if (light) l = Math.min(1, l * light[k]); rgb[k] += l / n; return enc(l) * (N - 1); });
    const a = q.map(x => Math.min(N - 2, Math.floor(x)));
    for (let k = 0; k < 8; k++) {
      const d = [k >> 2, k >> 1 & 1, k & 1], w = d.reduce((m, x, j) => m * (x ? q[j] - a[j] : 1 - q[j] + a[j]), 1) / n;
      const at = ((a[0] + d[0]) * N + a[1] + d[1]) * N + a[2] + d[2];
      for (let c = 0; c < p.length; c++) p[c] += w * P[c * n3 + at];
    }
  }
  CLASSES.forEach((c, i) => p[i] *= NAME_WEIGHT[c] || 1);
  const [R, G, B] = rgb, L = .2104542553 * Math.cbrt(.4122214708 * R + .5363325363 * G + .0514459929 * B) + .7936177850 * Math.cbrt(.2119034982 * R + .6806995451 * G + .1073969566 * B) - .0040720468 * Math.cbrt(.0883024619 * R + .2817188376 * G + .6299787005 * B);
  return {p, L};
}
/* -> ["Dark green", "or gray"]; the second part only when it is a close call */
function nameOf({p, L}) {
  const o = [...p.keys()].sort((a, b) => p[b] - p[a]).map(i => CLASSES[i]), q = c => p[CLASSES.indexOf(c)], [dark, pale] = DARK_LIGHT[o[0]], word = T.words[o[0]];
  const full = up(L < dark ? T.dark(word) : L > pale ? T.pale(word) : word);
  if (o[0] === 'gray' && L > pale) return [full, T.or(T.words.white)]; // cameras darken white
  return [full, q(o[1]) > q(o[0]) * .6 ? T.or(T.words[o[1]]) : ''];
}
const SPOT = 16, spotPx = new Uint8Array(SPOT * SPOT * 4);
let named = 0;
function nameSpot(t, sx, sy) {
  if (!P || t - named < 120) return; named = t;
  into(masks.spot, SPOT, SPOT); gl.useProgram(U.pr); gl.uniform1i(U.on, 0); gl.uniform1f(U.flip, 1);
  gl.uniform2f(U.sc, sx * 30 / cv.clientWidth, sy * 30 / cv.clientHeight); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  gl.readPixels(0, 0, SPOT, SPOT, gl.RGBA, gl.UNSIGNED_BYTE, spotPx); gl.uniform1f(U.flip, -1); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  const now = readSpot(spotPx);
  if (!mix) mix = now; else { mix.p = mix.p.map((x, i) => x * .65 + now.p[i] * .35); mix.L = mix.L * .65 + now.L * .35; } // steady words
  const [a, b] = nameOf(mix);
  if ($('name').textContent !== a) $('name').textContent = a;
  if ($('maybe').textContent !== b) $('maybe').textContent = b;
}
/* Once a second, say so when the chosen color is nowhere in the picture */
let checked = 0, counts = null;
function checkEmpty(t, sx, sy) {
  if (t - checked < 1000) return; checked = t;
  const w = Math.round(v.videoWidth / 8), h = Math.round(v.videoHeight / 8); drawMask(masks.tiny, w, h);
  if (!counts || counts.length !== w * h * 4) counts = new Uint8Array(w * h * 4);
  gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, counts);
  let n = 0; // only the part of the picture that is on screen
  for (let y = Math.ceil(h * (1 - sy) / 2); y < h * (1 + sy) / 2; y++) for (let x = Math.ceil(w * (1 - sx) / 2); x < w * (1 + sx) / 2; x++) if (counts[(y * w + x) * 4] > 127) n++;
  const name = T.words[S.mode], text = n < 8 ? T.none(name) : T.showing(name);
  if ($('top').textContent !== text) $('top').textContent = text;
}
function frame(t) {
  requestAnimationFrame(frame);
  if (!v.videoWidth || v.readyState < 2 || !U || $('cam').inert) return;
  const d = Math.min(window.devicePixelRatio || 1, 2), w = Math.round(cv.clientWidth * d), h = Math.round(cv.clientHeight * d);
  if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
  if (!paused || !ready) { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, v); ready = true; }
  const ca = w / h, va = v.videoWidth / v.videoHeight;
  const sx = va > ca ? ca / va : 1, sy = va > ca ? 1 : va / ca, on = S.mode !== 'normal' && !!P;
  if (on) { checkEmpty(t, sx, sy); drawMask(masks.full, v.videoWidth >> 1, v.videoHeight >> 1); gl.bindFramebuffer(gl.FRAMEBUFFER, null); }
  else nameSpot(t, sx, sy);
  gl.viewport(0, 0, w, h); gl.useProgram(U.pr);
  gl.uniform2f(U.sc, sx, sy); gl.uniform1i(U.on, on ? 1 : 0);
  gl.uniform1f(U.tm, (t || 0) / 1000 % 1000); gl.uniform1f(U.px, d);
  gl.uniform2f(U.tx, 1 / v.videoWidth, 1 / v.videoHeight);
  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
}

/* ---------- Camera ---------- */
let busy = false, wanted = false, looping = false;
async function start() {
  wanted = true;
  if (busy || v.srcObject || !S.seen || !U) return;
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) return fail(T.noCamera);
  busy = true;
  try {
    const st = await navigator.mediaDevices.getUserMedia({audio: false, video: {facingMode: {ideal: 'environment'}, width: {ideal: 1280}, height: {ideal: 720}}});
    if (!wanted) st.getTracks().forEach(k => k.stop());
    else {
      v.srcObject = st; await v.play(); $('msg').style.display = 'none';
      if (!looping) { looping = true; requestAnimationFrame(frame); }
    }
  } catch (e) {
    if (wanted) fail(e.name === 'NotAllowedError' ? T.denied : T.camFailed);
  }
  busy = false;
  if (wanted && !v.srcObject && $('msg').style.display !== 'flex') start();
}
function stop() { wanted = false; if (v.srcObject) { v.srcObject.getTracks().forEach(k => k.stop()); v.srcObject = null; } }
window.camStart = start; window.camStop = stop; // called by the Android activity
document.addEventListener('visibilitychange', () => document.hidden ? stop() : start());

/* ---------- Screens ---------- */
function show(id) {
  for (const s of ['home', 'pick', 'test', 'reveal']) $(s).hidden = s !== id;
  $('cam').inert = !!id;
  if (id === 'home') { $('skip').textContent = S.seen ? T.close : T.skip; $('reset').hidden = !S.seen; }
}
function finish() { S.seen = true; save(); show(null); drawModes(); start(); }
$('skip').onclick = finish;
$('reset').onclick = () => { S.buttons = DEFAULT.slice(); S.mode = 'red'; finish(); };
$('goPick').onclick = () => openPick(S.buttons);
$('goTest').onclick = () => startTest();
$('pickBack').onclick = $('testBack').onclick = () => { clearTimeout(nudge); show('home'); };
/* Android back button: true when it was used inside the page */
window.appBack = () => { if (!$('home').hidden) { if (!S.seen) return false; finish(); return true; } if ($('cam').inert) { show('home'); return true; } return false; };

let chosen = [];
function openPick(sel) {
  chosen = sel.slice();
  const box = $('list'); box.textContent = '';
  for (const k of Object.keys(COLORS)) {
    const b = document.createElement('button'), i = document.createElement('i'); b.type = 'button'; b.dataset.k = k;
    i.style.background = COLORS[k].sw; b.append(i, T.colors[k]);
    b.onclick = () => { chosen = chosen.includes(k) ? chosen.filter(x => x !== k) : chosen.concat(k); paint(); };
    box.append(b);
  }
  const paint = () => {
    for (const b of box.children) { const on = chosen.includes(b.dataset.k); b.setAttribute('aria-pressed', on); b.disabled = !on && chosen.length >= MAX; }
    $('done').disabled = !chosen.length;
  };
  paint(); show('pick'); $('pick').querySelector('.body').scrollTop = 0;
}
$('done').onclick = () => { S.buttons = chosen.slice(); if (!S.buttons.includes(S.mode)) S.mode = S.buttons[0]; finish(); };

/* ---------- Mix-up test: find the odd tile. Pairs checked in tools/pairs.py ---------- */
const PAIRS = [ // OKLCH [lightness, chroma, hue]. Red and Green always stay; "add" is the extra button, most useful first
  {id: 'pink-gray', a: [.70, .085, 350], b: [.70, 0, 0], add: 'pink'},
  {id: 'violet-blue', a: [.52, .14, 300], b: [.52, .14, 268], add: 'violet'},
  {id: 'green-brown', a: [.50, .085, 128], b: [.50, .085, 58], add: 'brown'},
  {id: 'lime-yellow', a: [.86, .17, 121], b: [.86, .17, 95], add: 'yellow'},
  {id: 'red-green', a: [.58, .13, 33], b: [.58, .13, 125]}
];
const pairName = p => p.id.split('-').map(c => T.colors[c]).join(' / ');
const CONTROL = {id: 'control', a: [.46, .13, 258], b: [.80, .13, 88]}; // dark blue against light yellow: everyone sees it
function css([L, a, b]) {
  const l = (L + .3963377774 * a + .2158037573 * b) ** 3, m = (L - .1055613458 * a - .0638541728 * b) ** 3, s = (L - .0894841775 * a - 1.2914855480 * b) ** 3;
  return 'rgb(' + [4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.7076147010 * s]
    .map(x => Math.round(255 * Math.min(1, Math.max(0, x <= .0031308 ? 12.92 * x : 1.055 * x ** (1 / 2.4) - .055)))).join(',') + ')';
}
const lab = ([L, C, h]) => [L, C * Math.cos(h * Math.PI / 180), C * Math.sin(h * Math.PI / 180)];
const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

/* Type test: steps away from gray along the line each kind of color blindness can't see (CIE 1976 u'v', as in the
   Cambridge Colour Test). The line that needs the biggest step tells the type. Geometry checked in tools/axes.py. */
const AXES = [
  {id: 'protan', point: [.658, .501], sign: 1, max: 6},
  {id: 'deutan', point: [-1.217, .782], sign: -1, max: 6},
  {id: 'tritan', point: [.257, 0], sign: 1, max: 4}
];
const STEP = [.008, .11], GRID = Array.from({length: 41}, (_, i) => Math.log(.006) + i * (Math.log(.4) - Math.log(.006)) / 40);
function axisColor(a, step, Y) {
  let dx = a.point[0] - .19783, dy = a.point[1] - .46832; const d = Math.hypot(dx, dy) * a.sign;
  const u = .19783 + step * dx / d, w = .46832 + step * dy / d, X = Y * 9 * u / (4 * w), Z = Y * (12 - 3 * u - 20 * w) / (4 * w);
  return 'rgb(' + [3.2409699 * X - 1.5373832 * Y - .4986108 * Z, -.9692436 * X + 1.8759675 * Y + .0415551 * Z, .0556301 * X - .2039770 * Y + 1.0569715 * Z].map(x => Math.round(255 * enc(Math.min(1, Math.max(0, x))))).join(',') + ')';
}
/* What the answers so far say about the smallest visible step: chance of each value in GRID */
function belief(answers) {
  const p = GRID.map(g => answers.reduce((m, [step, ok]) => { const hit = .08 + .88 / (1 + Math.exp(-5 * (Math.log(step) - g))); return m * (ok ? hit : 1 - hit); }, 1));
  const sum = p.reduce((x, y) => x + y), q = p.map(x => x / sum), mean = q.reduce((m, x, i) => m + x * GRID[i], 0);
  return {q, mean, sd: Math.sqrt(q.reduce((m, x, i) => m + x * (GRID[i] - mean) ** 2, 0)), limit: Math.exp(mean)};
}
function axisState(a) {
  const h = steps[a.id] || [], b = belief(h);
  const beyond = h.filter(([s, ok]) => s === STEP[1] && !ok).length > 1 && !h.some(([s, ok]) => s === STEP[1] && ok);
  return {done: h.length >= a.max || beyond || (h.length > 3 && b.sd < .3), step: h.length ? Math.min(STEP[1], Math.max(STEP[0], b.limit)) : .045, b};
}

let now = null, count = 0, hits = {}, steps = {}, missed = {}, shown = null, tally = null, look = 500, nudge = 0;
/* Each pair starts at a medium difference. Seen: ask again to be sure. Missed: move to the full difference and ask until two answers agree. */
function state(p) {
  const h = hits[p.id] || [], n = (a, v) => a.filter(x => x === v).length;
  if (!h.length) return {level: .6};
  if (h[0]) return n(h, true) > 1 ? {done: true, miss: 0} : n(h, false) > 1 ? {done: true, miss: 1} : {level: .6};
  const full = h.slice(1), no = n(full, false), yes = n(full, true);
  return no > 1 || yes > 1 ? {done: true, miss: 1 + no / full.length} : {level: 1}; // 1 = only subtle differences, 2 = even big ones
}
const isAxis = x => !!x.point, over = x => isAxis(x) ? axisState(x).done : state(x).done, asked = x => ((isAxis(x) ? steps : hits)[x.id] || []).length;
function startTest() { hits = {}; steps = {}; missed = {}; tally = {right: 0, wrong: 0, cant: 0, quick: 0, spots: []}; count = 0; now = null; show('test'); nextTest(); }
function nextTest() {
  const all = PAIRS.concat(AXES), open = all.filter(x => !over(x));
  if (!open.length) return showResult();
  $('prog').style.width = 100 * all.reduce((m, x) => m + (over(x) ? 1 : Math.min(.85, asked(x) / (x.max || 3.5))), 0) / all.length + '%';
  $('tip').textContent = count < 3 ? T.tipStart : T.tip;
  const least = Math.min(...open.map(asked)), next = open.filter(x => x !== now && asked(x) <= least + 1), control = hits.control || [];
  const easy = [4, 13, 22].includes(count) || (control.includes(false) && control.length < 4 && count % 4 === 0);
  now = easy ? CONTROL : shuffle(next.length ? next : open)[0];
  const where = Math.floor(Math.random() * 9), box = $('tiles'), order = shuffle([0, 1, 2, 3, 4, 5, 6, 7, 8]); box.textContent = ''; // order: brightness must give nothing away
  shown = {where, tiles: [], at: performance.now(), step: 0};
  let tile;
  if (isAxis(now)) { shown.step = axisState(now).step; tile = (i, odd) => axisColor(now, odd ? shown.step : 0, .18 * .7 * 2 ** (order[i] / 8)); }
  else {
    const level = now === CONTROL ? 1 : state(now).level; let A = lab(now.a), B = lab(now.b); if (Math.random() < .5) [A, B] = [B, A];
    const other = A.map((x, i) => x + (B[i] - x) * level);
    tile = (i, odd) => { const c = (odd ? other : A).slice(); c[0] += (order[i] - 4) * .015; return css(c); };
  }
  for (let i = 0; i < 9; i++) {
    const b = document.createElement('button'), c = tile(i, i === where); b.type = 'button'; shown.tiles.push(c);
    b.style.background = c; b.setAttribute('aria-label', T.tile(i + 1)); b.onclick = () => answer(i); box.append(b);
  }
  clearTimeout(nudge); nudge = setTimeout(() => { $('tip').textContent = T.tipStuck; }, 15000);
}
function answer(i) { // tile number, or -1 for "I can't tell"
  if (performance.now() - shown.at < look) { tally.quick++; $('tip').textContent = T.tipQuick; return; }
  const ok = i === shown.where; count++;
  tally[ok ? 'right' : i < 0 ? 'cant' : 'wrong']++; if (i >= 0 && !ok) tally.spots.push(i);
  if (isAxis(now)) (steps[now.id] = steps[now.id] || []).push([shown.step, ok]);
  else { if (!ok) missed[now.id] = shown; (hits[now.id] = hits[now.id] || []).push(ok); }
  nextTest();
}
$('cant').onclick = () => answer(-1);

/* Type from the three limits. Approximate borders: there are no published norms for a phone screen. */
function verdict() {
  const [pro, deu, tri] = AXES.map(a => axisState(a).b), rg = Math.sqrt(pro.limit * deu.limit), worst = Math.max(pro.limit, deu.limit);
  let more = 0; pro.q.forEach((x, i) => deu.q.forEach((y, j) => { const d = GRID[i] - GRID[j] - .08; if (d > 0) more += x * y; else if (d === 0) more += x * y / 2; })); // chance that the protan line is the harder one
  const strength = x => x > .1 ? 'strong' : x > .055 ? 'moderate' : 'mild', red = rg > .03, blue = tri.limit > .045;
  if (red && blue) return {type: 'all', more};
  if (blue) return {type: 'tritan', strength: strength(tri.limit), more};
  if (!red) return {type: 'none', more};
  return {type: more > .8 ? 'protan' : more < .2 ? 'deutan' : 'redgreen', strength: strength(worst), more};
}
/* Were these real answers? Returns reasons not to trust them. */
function doubts() {
  const c = (hits.control || []).filter(x => !x).length, out = [], top = Math.max(0, ...tally.spots.map(x => tally.spots.filter(y => y === x).length));
  if (c) out.push(T.easy(c));
  if (tally.spots.length > 5 && top > tally.spots.length * .6) out.push(T.sameSpot);
  if (tally.quick > 4) out.push(T.tooFast(tally.quick));
  return {out, void: c > 1 || (c > 0 && out.length > 1) || (tally.spots.length > 5 && top > tally.spots.length * .6)};
}
function showResult() {
  clearTimeout(nudge);
  const d = doubts(), w = verdict(), mixed = PAIRS.filter(p => state(p).miss).sort((x, y) => state(y).miss - state(x).miss), apart = PAIRS.filter(p => !state(p).miss);
  const say = (id, text) => { $(id).textContent = text; $(id).hidden = !text; };
  if (d.void) { say('verdict', T.voidTitle); say('about', T.voidText); }
  else if (w.type === 'all') { say('verdict', T.allTitle); say('about', T.allText); }
  else if (w.type === 'none') { say('verdict', T.noneTitle); say('about', (mixed.length ? T.noneMissed : T.noneApart) + ' ' + T.noneMild); }
  else { say('verdict', T.likely(T[w.type][0], T[w.strength])); say('about', T[w.type][1]); }
  say('warn', d.out.concat(d.out.length && !d.void ? T.care : []).join(' '));
  $('bars').hidden = d.void;
  AXES.forEach(a => { const l = axisState(a).b.limit; $('bar-' + a.id).style.width = Math.round(100 * Math.min(1, Math.max(.06, Math.log(l / .01) / Math.log(12)))) + '%'; });
  say('answers', T.answers(tally.right, tally.wrong, tally.cant) + (apart.length && !d.void ? ' ' + T.apart(apart.map(p => pairName(p).toLowerCase()).join(', ')) : ''));
  chosen = d.void || !mixed.length ? S.buttons.slice() : DEFAULT.concat(mixed.filter(p => p.add).map(p => p.add)).slice(0, MAX);
  if (!d.void && w.type === 'tritan') chosen = ['blue', 'green', 'yellow', 'violet'];
  const box = $('grids'); box.textContent = ''; $('missedBox').hidden = d.void || !mixed.length;
  for (const p of mixed) { // the tiles this person missed, with the app's own stripes on the odd one
    const f = document.createElement('figure'), g = document.createElement('div'), c = document.createElement('figcaption'), h = hits[p.id];
    c.textContent = pairName(p); const n = document.createElement('span'); n.textContent = T.missedOf(h.filter(x => !x).length, h.length); c.append(n);
    missed[p.id].tiles.forEach((color, i) => { const t = document.createElement('i'); t.style.backgroundColor = color; if (i === missed[p.id].where) t.className = 'odd'; g.append(t); });
    f.append(g, c); box.append(f);
  }
  $('yours').textContent = chosen.map(k => T.colors[k]).join(', ');
  $('again').hidden = !d.void && w.type !== 'all';
  $('use').style.setProperty('--c', COLORS[chosen[0]].sw); $('use').classList.toggle('go', !d.void); // after a cancelled test, Try again comes first
  show('reveal'); $('reveal').querySelector('.body').scrollTop = 0;
}
$('again').onclick = () => startTest();
$('use').onclick = () => { S.buttons = chosen.slice(); S.mode = S.buttons[0]; finish(); };
$('change').onclick = () => openPick(chosen);

/* ---------- Start ---------- */
fetch('colors.bin').then(r => { if (!r.ok) throw 0; return r.arrayBuffer(); }).then(b => { P = new Uint8Array(b); buildTable(); })
  .catch(() => fail(T.loadFailed));
if (!gl) fail(T.noWebgl);
else {
  try { initGL(); } catch (e) { fail(T.glFailed + ' ' + e.message); }
  cv.addEventListener('webglcontextlost', e => { e.preventDefault(); U = null; });
  cv.addEventListener('webglcontextrestored', initGL);
}
cv.setAttribute('aria-label', T.canvas); $('tol').setAttribute('aria-label', T.slider);
drawModes();
if (S.seen) start(); else show('home');
if ('serviceWorker' in navigator && location.origin !== 'https://localhost') navigator.serviceWorker.register('sw.js').catch(() => {});
