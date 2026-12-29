// People: bodies with 22 bones. Walking and running are captured from real people; standing, creeping and the bow are posed here, with feet and hands placed by two-bone reach.
import * as THREE from '../vendor/three.module.min.js';
import { clamp, mix } from './kit.js';
export const PAR = [-1, 0, 1, 2, 3, 4, 3, 6, 7, 8, 3, 10, 11, 12, 0, 14, 15, 16, 0, 18, 19, 20], NB = 33, V3 = THREE.Vector3, Qt = THREE.Quaternion;
const un64 = s => { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a; };
export function bodyGeometry(d) {
  const n = d.n, g = new THREE.BufferGeometry(), q = new Uint16Array(un64(d.p).buffer), P = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) P[i] = d.lo[i % 3] + q[i] / 65535 * d.span;
  const N = new Int8Array(un64(d.N).buffer), N4 = new Int8Array(n * 4); for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) N4[i * 4 + j] = N[i * 3 + j];
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N4, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(un64(d.u).buffer), 2, true)); g.setAttribute('skinWeight', new THREE.BufferAttribute(un64(d.w), 4, true)); g.setAttribute('skinIndex', new THREE.BufferAttribute(un64(d.b), 4)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(un64(d.i).buffer), 1)); g.boundingSphere = new THREE.Sphere(new V3(0, 1, 0), 1.6); return g;
}
const P = Array.from({ length: NB }, () => new V3()), R = Array.from({ length: NB }, () => new Qt()), a = new V3(), b = new V3(), c = new V3(), d = new V3(), e = new V3(), f = new V3(), q1 = new Qt(), q2 = new Qt(), m1 = new THREE.Matrix4(), m2 = new THREE.Matrix4(), eu = new THREE.Euler(), AX = new V3(1, 0, 0);
const X = new V3(), Y = new V3(), Zv = new V3();
/** Turn that takes direction d0 with side n0 to d1 with side n1. */
function turn(d0, n0, d1, n1, out) { X.copy(d0).normalize(); Zv.crossVectors(X, n0).normalize(); Y.crossVectors(Zv, X); m1.makeBasis(X, Y, Zv); X.copy(d1).normalize(); Zv.crossVectors(X, n1).normalize(); Y.crossVectors(Zv, X); m2.makeBasis(X, Y, Zv); q1.setFromRotationMatrix(m1).invert(); return out.setFromRotationMatrix(m2).multiply(q1); }
export class Person {
  constructor(def, geo, mat, more = []) {
    this.J = def.J.map(j => new V3(...j)); this.f = def.fing; const sk = this.sk = new THREE.Skeleton(Array.from({ length: NB }, () => new THREE.Bone())); sk.update = () => {}; sk.computeBoneTexture(); this.out = sk.boneTexture.image.data;
    const o = this.mesh = new THREE.SkinnedMesh(geo, mat); o.bindMode = THREE.DetachedBindMode; o.bind(sk, new THREE.Matrix4()); o.matrixAutoUpdate = false; o.frustumCulled = false; o.castShadow = true; o.receiveShadow = true; this.head = new THREE.Matrix4(); this.k = def.H / 1.78; this.all = [o]; this.fine = []; for (const [g, m, cast, fine] of more) { const q = new THREE.SkinnedMesh(g, m); q.bindMode = THREE.DetachedBindMode; q.bind(sk, new THREE.Matrix4()); q.matrixAutoUpdate = false; q.frustumCulled = false; q.castShadow = cast; q.receiveShadow = true; this.all.push(q); if (fine) this.fine.push(q); }
  }
  rot(i, x, y, z) { R[i].setFromEuler(eu.set(x, y, z)); if (PAR[i] >= 0) R[i].premultiply(R[PAR[i]]); this.joint(i); }
  joint(i) { const p = PAR[i]; if (p >= 0) P[i].copy(this.J[i]).sub(this.J[p]).applyQuaternion(R[p]).add(P[p]); }
  /** Bends the limb that starts at bone i so that its end is at T; pole is where the knee or elbow points. */
  reach(i, T, pole, rest) {
    const J = this.J; this.joint(i); a.copy(J[i + 1]).sub(J[i]); b.copy(J[i + 2]).sub(J[i + 1]); const A = a.length(), B = b.length(); c.copy(T).sub(P[i]); const D = Math.min(c.length(), (A + B) * .998); c.normalize(); const h = clamp((A * A + D * D - B * B) / (2 * A * D), -1, 1), x = A * h, y = A * Math.sqrt(1 - h * h); d.copy(pole).addScaledVector(c, -pole.dot(c)).normalize(); e.copy(c).multiplyScalar(x).addScaledVector(d, y); f.copy(c).multiplyScalar(D).sub(e); const cc = e.clone(), dd = f.clone(); turn(a, rest, cc, pole, R[i]); this.joint(i + 1); turn(b, rest, dd, pole, R[i + 1]); this.joint(i + 2);
  }
  finish(curl = .35) {
    for (let h = 0; h < 2; h++) { const F = this.f?.[h], hand = h ? 13 : 9, k = 24 + h * 2; if (F) { a.set(...F[2]); let p = this.J[hand]; for (let j = 0; j < 2; j++) { const at = b.set(...F[j]), par = j ? k : hand; P[k + j].copy(at).sub(p).applyQuaternion(R[par]).add(P[par]); R[k + j].copy(R[par]).multiply(q2.setFromAxisAngle(a, curl * (h ? 1 : 1) * (j ? 1.25 : 1))); p = j ? p : at.clone(); } } else { R[k].copy(R[hand]); P[k].copy(P[hand]); R[k + 1].copy(R[hand]); P[k + 1].copy(P[hand]); } }
    const O = this.out; for (let i = 0; i < NB; i++) { if (i === 32) { O.copyWithin(512, 144, 160); const k = this.sling || 0; if (k > 0) { this.back ??= new THREE.Matrix4().makeBasis(b.set(.89, -.456, 0), c.set(0, 0, -1), d.set(.456, .89, 0)).setPosition(0, 0, 0).multiply(m2.makeTranslation(.3, -.87, .06)).premultiply(m2.makeTranslation(.02, this.J[3].y - .06, .3)); m1.fromArray(O, 48).multiply(this.back); for (let j = 0; j < 16; j++) O[512 + j] += (m1.elements[j] - O[512 + j]) * k; } continue; } let r = R[i], p = P[i], j; if (i < 22) j = this.J[i]; else if (i < 24) { r = R[i === 22 ? 9 : 13]; p = P[i === 22 ? 9 : 13]; j = this.J[i === 22 ? 9 : 13]; } else if (i < 28) { const F = this.f?.[(i - 24) >> 1]; j = F ? c.set(...F[(i - 24) & 1]) : this.J[i < 26 ? 9 : 13]; } else if (this.tail) { // plait (28, 29) and the loose ends of the sash (30, 31) swing by themselves
        const t = this.tail, w = this.sw ??= new Float32Array(8), par = i < 30 ? 3 : 0; j = c.set(...t[i - 28]); if (i === 29) { r = q3.copy(R[3]).multiply(q5.setFromEuler(eu.set(w[2] * 1.5, 0, w[3] * 1.5))); p = a.copy(j).sub(b.set(...t[0])).applyQuaternion(q4.copy(R[3]).multiply(q5.setFromEuler(eu.set(w[0], 0, w[1])))).add(b.sub(this.J[3]).applyQuaternion(R[3]).add(P[3])); } else { const k = i === 28 ? 0 : 4; let x = w[k], z = w[k + 1]; if (i > 29) { const s = i === 30 ? 1 : -1; let f = 0; for (const h of [14, 18]) { b.set(0, -1, 0).applyQuaternion(R[h]).applyQuaternion(q4.copy(R[0]).invert()); f = Math.max(f, Math.atan2(-b.z * s, -b.y)); } x = Math.max(x * s, f * .92) * s; } r = q3.copy(R[par]).multiply(q5.setFromEuler(eu.set(x, 0, z))); p = a.copy(j).sub(this.J[par]).applyQuaternion(R[par]).add(P[par]); }
      } else { r = R[5]; p = P[5]; j = this.J[5]; }
      m1.makeRotationFromQuaternion(r); const E = m1.elements; d.copy(j).applyQuaternion(r); E[12] = p.x - d.x; E[13] = p.y - d.y; E[14] = p.z - d.z; O.set(E, i * 16); if (i === 5) this.head.copy(m1); } if (this.mt > 0) { const w = this.old, t = this.mt * this.mt * (3 - 2 * this.mt); for (let i = 0; i < NB * 16; i++) O[i] += (w[i] - O[i]) * t; } this.sk.boneTexture.needsUpdate = true;
  }
  /** The whole figure. s: { ph, go, aim, draw, pitch, ride, rein, swing, air, namaste, look, bend, seat, dir, lean, bank }
   *  go: 0 stands, 1 walks, 1.5 jogs, 2 sprints. ph: 0 left heel lands, half a turn later the right one. */
  act(s) {
    if (s.climb) return this.climb(s.climb); if (s.h?.B) return this.ride(s); if (s.ride || !STEPS) return this.sit(s);
    const J = this.J, g = clamp(s.go || 0, 0, 2), w = s.ph || 0, aim = s.aim || 0, air = clamp(s.air || 0, 0, 1), br = s.breath || 0, lo = s.low || 0, gd = s.guard || 0, L = this.L ??= Array.from({ length: 22 }, () => new Qt());
    const amp = g < 1 ? g ** .6 : 1, fast = clamp((g - 1) * 2, 0, 1), top = clamp((g - 1.5) * 2, 0, 1), move = clamp(g * 4, 0, 1), still = 1 - move, dir = (s.dir || 0) * move, A = g <= 1.5 ? STEPS.walk : STEPS.jog, B = g <= 1.5 ? STEPS.jog : STEPS.run, mixAB = g <= 1.5 ? fast : top;
    const up = 1 - aim * .85, bow = this.bow ? 1 : 0;
    for (let i = 0; i < 22; i++) { A.at(i, w, L[i]); if (mixAB > 0) L[i].slerp(B.at(i, w, q2), mixAB); let k = amp; if (i > 0 && i < 6) k *= up; else if (i > 5 && i < 14) k *= 1 - aim; if (bow && i > 5 && i < 10) k *= .5; if (k < 1) L[i].slerp(ID, 1 - k); }
    if (top > 0) for (const i of [14, 18]) more(L[i], 1 + .2 * top); // a sprint reaches further than the captured run
    if (still > .01) { // standing: weight on one leg, arms hanging loose, a slow shift from side to side
      const t = this.idle = (this.idle ?? Math.random() * 9) + .004, sh = Math.sin(t) * still * (1 - aim) * (1 - lo); lift(L[0], 0, .05 * sh, .035 * sh); lift(L[1], .015 * br, 0, -.03 * sh); lift(L[3], -.02 * br, -.03 * sh, -.03 * sh); lift(L[4], .03, .08 * Math.sin(t * .7) * still, .02 * sh);
      const a = still * (1 - aim); lift(L[7], .06 * a, 0, .1 * a); lift(L[11], .1 * a, 0, -.1 * a); lift(L[8], .22 * a, 0, 0); lift(L[12], .3 * a, 0, 0); }
    if (air > 0) for (const [i, x, y, z] of [[1, -.05, 0, 0], [3, -.06, 0, 0], [7, -.5, 0, -.42], [8, .7, 0, 0], [11, .55, 0, .42], [12, .8, 0, 0], [14, -.12, 0, 0], [15, -.75, 0, 0], [16, -.35, 0, 0], [18, .85, 0, 0], [19, -1.15, 0, 0], [20, -.2, 0, 0]]) { q3.setFromEuler(eu.set(x, y, z)); L[i].slerp(q3, Math.min(1, air * 1.2)); }
    const ro = s.roll || 0, tuck = ro > 0 && ro < 1 ? smooth3(0, .2, ro) * (1 - smooth3(.74, 1, ro)) : 0; // curled up to roll over one shoulder
    if (tuck) for (const [i, x, y, z] of TUCK) { q3.setFromEuler(eu.set(x, y, z)); L[i].slerp(q3, tuck); }
    const b = (s.bend || 0) * .33, tw = -.3 * aim, look = s.look || 0, ld = (s.lean || 0) * .5;
    lift(L[0], -.5 * lo - ld, -.28 * aim + dir * .75, s.bank || 0, true); lift(L[1], -b - ld * .3, tw - dir * .25, 0); lift(L[2], -.02 * aim - b, tw - dir * .25, 0); lift(L[3], -b, tw - dir * .25, -(s.bank || 0) * .4); lift(L[4], .03 * aim + b + ld * .5, aim * .5 + look * .5, 0); lift(L[5], b * .6 + lo * .42 + ld * .5 + (s.snap || 0) * .75, aim * .62 + look * .6, -(s.bank || 0) * .5);
    const r = A.root(w, T1); if (mixAB > 0) r.lerp(B.root(w, T2), mixAB); P[0].copy(J[0]).addScaledVector(r, amp * this.k); P[0].x += (this.idle ? Math.sin(this.idle) * .022 : 0) * still * (1 - lo); P[0].y -= lo * .43 + aim * .03; P[0].z += lo * .05; R[0].copy(L[0]); for (let i = 1; i < 22; i++) this.loc(i, L[i]);
    if (tuck) { // the ball turns once about its middle and always rests on whatever part of him is lowest
      const an = -6.2831853 * smooth3(.06, .9, ro), over = .45 * Math.sin(Math.PI * ro) * tuck; q3.setFromEuler(eu.set(an, 0, 0)); q2.setFromEuler(eu.set(0, over, over * .5)); q3.premultiply(q2); T1.set(0, P[0].y + .12, P[0].z - .16); for (let i = 0; i < 22; i++) { P[i].sub(T1).applyQuaternion(q3).add(T1); R[i].premultiply(q3); } let low = 9; for (let i = 0; i < 22; i++) low = Math.min(low, P[i].y - (i < 6 ? .125 : i === 16 || i === 17 || i === 20 || i === 21 ? .06 : .07)); for (let i = 0; i < 22; i++) P[i].y -= low; this.finish(1); return;
    }
    if (!air) { let low = 9; for (const i of [16, 20]) for (const [o, y, z] of SOLE) { const k = i + o; low = Math.min(low, P[k].y + a.set(0, -J[k].y + y, z).applyQuaternion(R[k]).y); } low += lo * .43; const d = low < 0 ? -low : -low * (1 - fast) * (1 - lo); for (let i = 0; i < 22; i++) P[i].y += d; } // the lowest foot always meets the ground
    if (still > .01 || lo > .03 || aim > .02) for (const [i, k] of [[14, -1], [18, 1]]) { // standing and creeping: feet are placed, knees follow
      const m = Math.min(1, g) , sw = w + k * -Math.PI / 2, st = aim * still, h = Math.max(lo, still); T3.copy(P[i + 2]); T1.set(J[i + 2].x + k * .03 * lo + k * .05 * st, J[i + 2].y + Math.max(0, Math.cos(sw)) * .1 * lo * m, J[i + 2].z + ((k > 0 ? .27 : -.17) * lo + (k > 0 ? .2 : -.2) * st) * (1 - m * .9) - Math.sin(sw) * .29 * lo * m + (k > 0 ? .035 : -.03) * still); T3.lerp(T1, h * (1 - air)); this.reach(i, T3, T2.set(k * (.12 + .33 * lo + .2 * st), .1, -1), FWD); q3.setFromEuler(eu.set(k > 0 && m < .5 ? -.35 * lo * (1 - m) : 0, -k * (.13 + .4 * st * (k > 0 ? 1 : 0)), 0)); R[i + 2].slerp(q3, h * (1 - air)); this.joint(i + 3); R[i + 3].copy(R[i + 2]); }
    if (bow && aim < .98) { q3.setFromEuler(eu.set(.12 + .1 * fast * Math.sin(w), .1, .12)); R[9].slerp(q3, (1 - aim) * (.55 + .45 * move)); } // the bow is carried level, along the way he goes
    if (gd > .03) { this.joint(7); T3.copy(P[9]).lerp(T1.set(-.05, P[3].y + .02, P[3].z - .44), gd); this.reach(7, T3, T2.set(-1, -.5, .1), BACK); q3.setFromEuler(eu.set(0, -Math.PI / 2, 0)); R[9].slerp(q3, gd); }
    this.arms(s, aim); this.finish(aim > .3 || s.rein || s.swing >= 0 ? 1.1 : s.namaste ? .05 : this.fist || (bow ? .9 : .4 + .5 * fast));
  }
  /** Lets hanging things lag behind the body. f, s: push forward and sideways, metres a second squared. */
  sway(dt, f, s) { if (!this.tail) return; const w = this.sw ??= new Float32Array(8), v = this.sv ??= new Float32Array(8), y = P[3].y, vy = (y - (this.y3 ?? y)) / dt, b = clamp((vy - (this.v3 ?? vy)) / dt, -30, 30); this.y3 = y; this.v3 = vy; const X = [clamp(f * .035, -.5, .5) + b * .006, clamp(s * .03, -.4, .4)], n = Math.min(4, Math.ceil(dt / .012)), h = dt / n; for (let k = 0; k < n; k++) for (const [i, K, D, m] of [[0, 120, 9, 1], [2, 60, 6, 1.2], [4, 70, 8, 1.3]]) for (const j of [0, 1]) { v[i + j] += ((X[j] * m - w[i + j]) * K - v[i + j] * D) * h; w[i + j] = clamp(w[i + j] + v[i + j] * h, -.7, .7); } }
  loc(i, q) { R[i].copy(R[PAR[i]]).multiply(q); this.joint(i); }
  /** What the hands do on top: reins, greeting, bow, sword. */
  arms(s, aim) {
    if (s.rein) for (const [i, k] of [[7, -1], [11, 1]]) this.reach(i, T1.set(k * .1, P[3].y - .02, P[3].z - .44), T2.set(k * .6, -1, .1), BACK);
    if (s.namaste) for (const [i, k] of [[7, -1], [11, 1]]) { this.reach(i, T1.set(k * .035, P[3].y + .13, P[3].z - .29), T2.set(k, -.7, .1), BACK); R[i + 2].setFromEuler(eu.set(2.5, 0, -k * .12)); }
    if (aim > .02) { const p = s.pitch || 0, cp = Math.cos(p), sp = Math.sin(p); // bow arm out along the shot, the other hand draws to the cheek
      this.joint(7); T1.set(0, sp, -cp).multiplyScalar(.5).add(P[7]); T1.x += .04; T3.copy(P[9]).lerp(T1, aim); this.reach(7, T3, T2.set(-.7, -.5, .2), BACK); q3.setFromEuler(eu.set(Math.PI / 2 + p, 0, 0)); R[9].slerp(q3, aim); T3.copy(P[9]); T2.set(.075, -.075, .02).add(P[5]); const d = s.draw || 0; T1.set(T3.x + .06, T3.y + sp * -.14, T3.z + .16 * cp).lerp(T2, d); this.joint(11); T3.copy(P[13]).lerp(T1, aim); this.reach(11, T3, T2.set(.7, .12 + sp * -.5, .9), BACK); R[13].copy(R[12]); }
    if (s.swing >= 0) { const t = s.swing, u = t < .45 ? t / .45 : 1 - (t - .45) / .55, up = t < .45; T1.set(mix(.34, up ? .3 : -.08, up ? u : 1 - u), up ? mix(1.0, 1.98, u) : mix(.85, 1.98, u ** 2), up ? mix(-.2, .2, u) : mix(-.62, .2, u)); this.reach(11, T1, T2.set(1, .1, .5), BACK); R[13].copy(R[12]); }
  }
  /** On a wall, facing it. c.w: how far the face of the wall is; c.ph: rounds of the limbs; c.mx, c.my: which way he moves; c.top: 0..1 pulling himself over the edge, whose height above his feet is c.edge. */
  climb(c) {
    const J = this.J, T = Math.max(0, c.top), over = c.top > 0, w = c.w, m = Math.min(1, Math.hypot(c.mx, c.my)), bow = Math.sin(Math.PI * Math.min(1, T * 1.08)), sw = Math.sin(6.2831853 * c.ph) * (.35 + .65 * m);
    P[0].set(sw * .035 * (1 - T), J[0].y - .06 - .36 * bow, mix(-w + .36, -.02, smooth3(.55, 1, T))); R[0].setFromEuler(eu.set(.05 * (1 - T) - .5 * bow, sw * .08 * (1 - T), -sw * .07 * (1 - T))); this.rot(1, -.02 - .2 * bow, -sw * .05, sw * .03); this.rot(2, -.02 - .2 * bow, -sw * .05, sw * .03); this.rot(3, -.02 - .1 * bow, -sw * .04, 0); this.rot(4, .12 + .25 * bow, 0, 0); this.rot(5, .18 + .3 * bow - .12 * T, c.mx * .3, 0); this.rot(6, 0, 0, 0); this.rot(10, 0, 0, 0);
    const limb = (f, out) => { f -= Math.floor(f); const A = .23; if (f < .6) { const a = A * (1 - 2 * f / .6); return out.set(c.dx * a, c.dy * a, 0); } const u = (f - .6) / .4, e = u * u * (3 - 2 * u), a = A * (2 * e - 1); return out.set(c.dx * a, c.dy * a, .13 * Math.sin(Math.PI * u) * (.3 + .7 * m)); };
    for (const [i, k, f0] of [[7, -1, 0], [11, 1, .5]]) { limb(c.ph + f0, T1); T1.x += k * .25; T1.y = Math.min(T1.y + J[3].y + .33, over ? 9 : c.edge + .02); T1.z += -w + .03; if (over) { T2.set(k * .26, c.edge + .05, -w - .1); T1.lerp(T2, smooth3(0, .12, T)); this.rot(i, .15, 0, k * .1); this.rot(i + 1, .35, 0, 0); this.rot(i + 2, 0, 0, 0); T1.lerp(T3.copy(P[i + 2]), smooth3(.55, .8, T)); } this.reach(i, T1, T2.set(k * .75, -1 + .6 * bow, .35), BACK); R[i + 2].copy(R[i + 1]); }
    for (const [i, k, f0] of [[14, -1, .5], [18, 1, 0]]) { limb(c.ph + f0, T1); T1.x += k * .17; T1.y += .36; T1.z += -w + .17; let toe = .35; if (over) { const a = k > 0 ? smooth3(.28, .5, T) : smooth3(.52, .8, T), up = Math.sin(Math.PI * a); T2.set(k * .12, c.edge + J[i + 2].y, -w - (k > 0 ? .34 : .48)); T1.lerp(T2, a); T1.y += up * .16; toe = .35 * (1 - a) - .5 * up; } this.reach(i, T1, T2.set(k * (.62 - .35 * T), .3, -1), FWD); R[i + 2].setFromEuler(eu.set(toe, -k * .2, 0)); this.rot(i + 3, -toe * .3, 0, 0); }
    this.finish(over && T > .5 ? .5 : .75);
  }
  /** On a moving horse. s.h: the horse (B its back, N its neck, pg gait, ph beat, w turn), s.tw: how far the horse points away from him, s.up: 0 beside the horse .. 1 in the saddle, s.side: -1 its left, 1 its right.
   *  Feet and hands hold on to the horse; hips, back and head absorb what is left of its movement. */
  ride(s) {
    const J = this.J, h = s.h, B = h.B, g = clamp(h.pg || 0, 0, 3), f = (h.ph || 0) % 1, go = Math.min(1, (h.v || 0) / 1.2), aim = s.aim || 0, up = s.up ?? 1, k = s.side || -1, br = s.breath || 0, tr = clamp(1 - Math.abs(g - 1), 0, 1) * go, cn = clamp(1 - Math.abs(g - 2), 0, 1) * go, gl = clamp(g - 2, 0, 1) * go, fly = h.jump || 0;
    const tw = s.tw || 0, over = Math.sign(tw) * Math.max(0, Math.abs(tw) - 1.9), hip = tw - over, ct = Math.cos(tw), st = Math.sin(tw); // hips stay with the horse; past a point the whole seat has to turn
    const back = (x, y, z, out, w = 1) => { const X = B[0] * x + B[1] * y + B[2] * z + B[3], Y = B[4] * x + B[5] * y + B[6] * z + B[7], Z = B[8] * x + B[9] * y + B[10] * z + B[11]; x = mix(x, X, w); y = mix(y, Y, w); z = mix(z, Z, w); return out.set(x * ct + z * st, y, -x * st + z * ct); };
    const nose = Math.atan2(B[9], B[10]), post = tr * Math.max(0, Math.sin(6.2831853 * (f * 2 - .1))) * .055, stand = gl * .085 + cn * .012 + fly * .1; // he rises to the trot and stands off the saddle at a gallop
    const lean = -.03 - .1 * tr - post * 1.4 - .1 * cn - .74 * gl * (1 - .75 * aim) - fly * .3 * clamp((h.vy || 0) * .2, -.4, 1), rock = cn * .1 * Math.cos(6.2831853 * (f - .1)) + gl * .05 * Math.cos(6.2831853 * (f - .1));
    if (up >= 1) {
      back(0, 1.545 + post + stand, .31 - stand * .8 - post * .4, P[0], .82); R[0].setFromEuler(eu.set(nose * .6 + lean * .55 + rock, hip, 0, 'YXZ')); eu.order = 'XYZ';
      q3.setFromEuler(eu.set(lean - nose * .15 - rock * .4 + .02 * br, -.3 * aim, 0)); // chest faces where he looks or shoots
      for (const [i, t] of [[1, .3], [2, .65], [3, 1]]) { R[i].copy(R[0]).slerp(q3, t); this.joint(i); }
      this.rot(4, -lean * .45 + .03, aim * .35 + (s.look || 0) * .5 - (h.w || 0) * .12 * -1, 0); this.rot(5, -lean * .42 + rock * .3 + (s.snap || 0) * .75, aim * .45 + (s.look || 0) * .6 + (h.w || 0) * .15, 0); this.rot(6, 0, 0, 0); this.rot(10, 0, 0, 0);
      for (const [i, e] of [[7, -1], [11, 1]]) { this.rot(i, .55, 0, e * .1); this.rot(i + 1, 1.0, 0, 0); this.rot(i + 2, 0, 0, 0); }
      if (s.rein) { const N = h.N, pull = clamp((N ? N[7] + N[5] * 1.66 + N[6] * -.93 - 1.66 : 0) * .5, -.07, .07); for (const [i, e] of [[7, -1], [11, 1]]) this.reach(i, back(e * .075 + (h.w || 0) * -.05, 1.74 + stand * .6 + pull * .5 + (e < 0 ? .04 : 0), -.12 - gl * .2 - Math.abs(pull) * .5, T1), T2.set(e * .7, -1, .25), BACK); }
      this.arms({ ...s, rein: 0 }, aim);
      for (const [i, e] of [[14, -1], [18, 1]]) { back(e * .43, .76, .2 + gl * .06, T1, .95); T2.set(e * .62, .12, -1); const x = T2.x; T2.x = x * ct + T2.z * st; T2.z = -x * st + T2.z * ct; this.reach(i, T1, T2, FWD); R[i + 2].setFromEuler(eu.set(.14 + nose * .5 - gl * .12, tw - e * .28, 0, 'YXZ')); eu.order = 'XYZ'; this.rot(i + 3, 0, 0, 0); }
      this.finish(aim > .3 || s.rein || s.swing >= 0 ? 1.1 : .6); return;
    }
    // getting on (and, run backwards, off): foot to the loop, hands on mane and saddle, spring up, far leg over the croup, settle
    const u = clamp(up, 0, 1), K = MOUNT, n = K.t.length; let i = 0; while (i < n - 2 && u > K.t[i + 1]) i++; const t = clamp((u - K.t[i]) / (K.t[i + 1] - K.t[i]), 0, 1), key = (L, out) => { const a = L[Math.max(0, i - 1)], b = L[i], c = L[i + 1], d = L[Math.min(n - 1, i + 2)]; for (let j = 0; j < out.length; j++) out[j] = .5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3); return out; };
    const hp = key(K.hip, K3a), hold = smooth3(.3, .6, u), bd = key(K.body, K3b), near = key(K.near, K3c), far = key(K.far, K3d); back(k * hp[0], hp[1], hp[2], P[0], hold); R[0].setFromEuler(eu.set(bd[0] * .5, k * bd[1], -k * bd[2], 'YXZ')); eu.order = 'XYZ'; this.rot(1, bd[0] * .2, -k * bd[1] * .1, 0); this.rot(2, bd[0] * .2, -k * bd[1] * .15, 0); this.rot(3, bd[0] * .15, -k * bd[1] * .15, 0); this.rot(4, -bd[0] * .3, -k * bd[1] * .1, 0); this.rot(5, -bd[0] * .35 - .12 * (1 - hold), -k * bd[1] * .1, 0); this.rot(6, 0, 0, 0); this.rot(10, 0, 0, 0);
    const nl = k < 0 ? 14 : 18, fl = k < 0 ? 18 : 14, nh = k < 0 ? 7 : 11, fh = k < 0 ? 11 : 7, grab = smooth3(0, .16, u), yw = k * bd[1], fx = -Math.sin(yw), fz = -Math.cos(yw);
    for (const [leg, F, w] of [[nl, near, smooth3(.12, .3, u)], [fl, far, hold]]) { back(k * F[0], F[1], F[2], T1, w); T2.set(fx + (leg === nl ? k * .45 : -k * .5) * hold, .15, fz); this.reach(leg, T1, T2, FWD); R[leg + 2].setFromEuler(eu.set(F[3], yw - (leg === 14 ? -1 : 1) * .15, 0, 'YXZ')); eu.order = 'XYZ'; this.rot(leg + 3, 0, 0, 0); }
    for (const [arm, near] of [[nh, 1], [fh, 0]]) { const e = arm === 7 ? -1 : 1; this.rot(arm, .1, 0, e * .1); this.rot(arm + 1, .3, 0, 0); this.rot(arm + 2, 0, 0, 0); T3.copy(P[arm + 2]); const fwd = smooth3(.5, .68, u); near ? back(k * .05, 1.7, -.36, T1) : back(k * mix(.1, -.09, fwd), 1.7, mix(.12, -.26, fwd), T1); T3.lerp(T1, grab); this.reach(arm, T3, T2.set(e * .8, -.6, .5), BACK); }
    this.finish(1);
  }
  /** Remembers the shape he has now, then eases from it into the next one. rel takes the old figure's space to the new one's. */
  keep() { (this.old ??= new Float32Array(NB * 16)).set(this.out.subarray(0, NB * 16)); }
  melt(rel) { const w = this.old; for (let i = 0; i < NB; i++) m1.fromArray(w, i * 16).premultiply(rel).toArray(w, i * 16); this.out.set(w); this.mt = 1; }
  /** On horseback, standing still: for the workshop. */
  sit(s) {
    const J = this.J, g = s.go || 0, run = clamp(g - 1, 0, 1), aim = s.aim || 0, br = s.breath || 0, tw = -.3 * aim, b = (s.bend || 0) * .33, look = s.look || 0; P[0].copy(J[0]); P[0].y -= aim * .03; R[0].setFromEuler(eu.set(-.06 - .16 * run, -.28 * aim, 0)); this.rot(1, -b, tw, 0); this.rot(2, -.02 - b + .012 * br, tw, 0); this.rot(3, .02 - b - .02 * br, tw, 0); this.rot(4, .03 + run * .06 + b, aim * .5 + look * .5, 0); this.rot(5, .02 + run * .08 + b * .6 + (s.snap || 0) * .75, aim * .62 + look * .6, 0); this.rot(6, 0, 0, 0); this.rot(10, 0, 0, 0);
    for (const [i, k] of [[7, -1], [11, 1]]) { this.rot(i, .5, 0, k * .09); this.rot(i + 1, 1.1, 0, 0); this.rot(i + 2, 0, 0, 0); } this.arms(s, aim);
    for (const [i, k] of [[14, -1], [18, 1]]) { this.reach(i, T1.set(k * .4, P[0].y - .62, -.2 + (s.seat || 0)), T2.set(k * .5, .25, -1), FWD); R[i + 2].setFromEuler(eu.set(.1, -k * .2, 0)); this.rot(i + 3, 0, 0, 0); } this.finish(aim > .3 || s.rein || s.swing >= 0 ? 1.1 : .45);
  }
  /** Where a point of the resting body now is, inside the figure's own space. */
  spot(bone, x, y, z, out) { const O = this.out, o = bone * 16; return out.set(O[o] * x + O[o + 4] * y + O[o + 8] * z + O[o + 12], O[o + 1] * x + O[o + 5] * y + O[o + 9] * z + O[o + 13], O[o + 2] * x + O[o + 6] * y + O[o + 10] * z + O[o + 14]); }
  place(m) { for (const o of this.all) { o.matrix.copy(m); o.matrixWorldNeedsUpdate = true; } }
  show(v, near = true, sh = true) { for (const o of this.all) o.visible = v && !o.off; if (v && !near) for (const o of this.fine) o.visible = false; if (this.sh !== sh) { this.sh = sh; for (const o of this.all) { o._c ??= o.castShadow; o.castShadow = sh && o._c; } } }
}
/** Captured steps: loops of 32 poses for 22 bones. */
let STEPS = null; const ID = new Qt(), SOLE = [[0, 0, .055], [1, 0, 0], [1, 0, -.07]];
class Loop { constructor(d) { const q = new Int16Array(un64(d.q).buffer); this.q = Float32Array.from(q, v => v / 32767); this.r = d.r; this.n = d.r.length; this.stride = d.stride; }
  at(i, w, out) { const n = this.n, t = ((w / 6.2831853 % 1) + 1) % 1 * n, a = Math.floor(t) % n, b = (a + 1) % n, q = this.q; return out.fromArray(q, (a * 22 + i) * 4).slerp(q4.fromArray(q, (b * 22 + i) * 4), t - Math.floor(t)).normalize(); }
  root(w, out) { const n = this.n, t = ((w / 6.2831853 % 1) + 1) % 1 * n, a = Math.floor(t) % n, b = (a + 1) % n, f = t - Math.floor(t), A = this.r[a], B = this.r[b]; return out.set(A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f, A[2] + (B[2] - A[2]) * f); } }
export const steps = d => { STEPS = { walk: new Loop(d.walk), jog: new Loop(d.jog), run: new Loop(d.run) }; };
/** How a speed in metres a second looks: 0 stands, 1 walks, 1.5 jogs, 2 sprints. */
export const gait = v => v < .15 ? 0 : v < 1.5 ? v / 1.5 : v < 3.4 ? 1 + (v - 1.5) / 3.8 : Math.min(2, 1.5 + (v - 3.4) / 9.6);
/** How fast the steps go round so that planted feet stay where they are. k: size of the person, low: creeping. */
export const pace = (v, go, k = 1, low = 0) => { if (v < .15) return 0; const g = Math.max(.12, go), l = g < 1 ? 1.57 * g ** .6 : g < 1.5 ? mix(1.57, 2.61, (g - 1) * 2) : mix(2.61, 3.7, (g - 1.5) * 2); return 6.2831853 * v / (mix(l, 1.16, low) * k); };
const lift = (q, x, y, z, first) => { q5.setFromEuler(eu.set(x, y, z)); return first ? q.premultiply(q5) : q.multiply(q5); }, more = (q, k) => { if (q.w < 0) q.set(-q.x, -q.y, -q.z, -q.w); const h = Math.acos(clamp(q.w, -1, 1)), s = Math.sin(h); if (s < 1e-4) return; const f = Math.sin(h * k) / s; q.set(q.x * f, q.y * f, q.z * f, Math.cos(h * k)); };
const q4 = new Qt(), q5 = new Qt(), T1 = new V3(), T2 = new V3(), T3 = new V3(), q3 = new Qt();
/** Getting on, by moments. Metres from the horse's middle on his side; body: lean, turn towards the horse, tip; feet end with the slope of the sole. */
const MOUNT = { t: [0, .2, .4, .58, .76, 1],
  hip: [[.74, .95, .2], [.7, .87, .18], [.55, 1.24, .18], [.27, 1.66, .17], [.03, 1.68, .25], [0, 1.545, .31]],
  body: [[-.08, 1.15, 0], [-.34, 1.05, .04], [-.42, .8, .1], [-.8, .42, .2], [-.5, .1, .04], [-.05, 0, 0]],
  near: [[.7, .08, .06, 0], [.47, .74, .06, .25], [.45, .76, .12, -.1], [.44, .76, .17, -.25], [.43, .76, .2, 0], [.43, .76, .2, .14]],
  far: [[.86, .08, .28, 0], [.82, .08, .32, 0], [.72, .36, .5, -.7], [.3, 1.62, 1.04, -1.1], [-.4, 1.3, .7, -.5], [-.43, .76, .2, .14]] };
/** Curled up: bone, then its turn. */
const TUCK = [[1, -.42, 0, 0], [2, -.42, 0, 0], [3, -.45, 0, 0], [4, -.45, 0, 0], [5, -.5, 0, 0], [7, .95, 0, -.12], [8, 1.75, 0, 0], [11, 1.05, 0, .12], [12, 1.7, 0, 0], [14, 1.95, 0, -.08], [15, -2.2, 0, 0], [16, -.35, 0, 0], [18, 2.05, 0, .08], [19, -2.15, 0, 0], [20, -.35, 0, 0]];
const K3a = [0, 0, 0], K3b = [0, 0, 0], K3c = [0, 0, 0, 0], K3d = [0, 0, 0, 0], smooth3 = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const HAND = new V3(), POLE = new V3(), BACK = new V3(0, 0, 1), FWD = new V3(0, 0, -1);

/** A person frozen in a pose, as an ordinary shape: for crowds and statues, which cost next to nothing. */
export function frozen(person, geo) { const g = new THREE.BufferGeometry(), n = geo.attributes.position.count, A = geo.attributes, P = new Float32Array(n * 3), N = new Float32Array(n * 3), O = person.out, v = new V3(), w = new V3(); for (let i = 0; i < n; i++) { let x = 0, y = 0, z = 0, a = 0, b = 0, c = 0; v.fromBufferAttribute(A.position, i); w.fromBufferAttribute(A.normal, i); for (let j = 0; j < 4; j++) { const k = A.skinWeight.getComponent(i, j); if (!k) continue; const o = A.skinIndex.getComponent(i, j) * 16; x += k * (O[o] * v.x + O[o + 4] * v.y + O[o + 8] * v.z + O[o + 12]); y += k * (O[o + 1] * v.x + O[o + 5] * v.y + O[o + 9] * v.z + O[o + 13]); z += k * (O[o + 2] * v.x + O[o + 6] * v.y + O[o + 10] * v.z + O[o + 14]); a += k * (O[o] * w.x + O[o + 4] * w.y + O[o + 8] * w.z); b += k * (O[o + 1] * w.x + O[o + 5] * w.y + O[o + 9] * w.z); c += k * (O[o + 2] * w.x + O[o + 6] * w.y + O[o + 10] * w.z); } P.set([x, y, z], i * 3); N.set([a, b, c], i * 3); } g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('uv', A.uv.clone()); g.setIndex(geo.index.clone()); return g; }
