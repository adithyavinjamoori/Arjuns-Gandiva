// How a horse moves. Each foot has its moment to land; between landings it folds, reaches forward and sets down again, and while it stands it stays where it is on the ground.
// Walk: four even beats. Trot: two diagonal pairs. Canter: three beats and a pause. Gallop: four quick beats and a pause. One shades into the next.
import * as THREE from '../vendor/three.module.min.js'; import { clamp, mix, smooth } from './kit.js';
const TAU = Math.PI * 2, V3 = THREE.Vector3, E = new THREE.Euler(0, 0, 0, 'YXZ'), M = Array.from({ length: 24 }, () => new THREE.Matrix4()), p = new V3(), q = new V3();
// landing moments: left hind, left fore, right hind, right fore
const LAND = [[0, .25, .5, .75], [0, .5, .5, 1], [0, .3, .3, .6], [0, .38, .13, .54]], DUTY = [.6, .42, .34, .26], LIFT = [.1, .17, .22, .27], NECK = [-.1, .02, -.1, -.34], LEGS = [[14, 0], [6, 1], [18, 2], [10, 3]];
const at = (T, g) => { const i = Math.min(2, Math.floor(g)); return mix(T[i], T[i + 1], g - i); };
/** Metres covered in one round of the legs. */
const LEN = [[0, .95], [1.6, 1.65], [3.6, 2.5], [7, 3.9], [10, 5], [13, 5.9], [17, 6.9], [22, 7.6]];
export const strideAt = v => { for (let i = 1; i < LEN.length; i++) if (v <= LEN[i][0]) return mix(LEN[i - 1][1], LEN[i][1], (v - LEN[i - 1][0]) / (LEN[i][0] - LEN[i - 1][0])); return 7.6; };
const set = (i, J, x, y, z, rx, ry = 0, rz = 0) => { M[i].makeRotationFromEuler(E.set(rx, ry, rz)); p.fromArray(J[i]).applyMatrix4(M[i]); M[i].setPosition(x - p.x, y - p.y, z - p.z); }, on = (i, j, J) => q.fromArray(J[j]).applyMatrix4(M[i]);
const ang = (y, z) => Math.atan2(z, y);
/** Moves horse a on by dt at speed v and writes its bones into out from place o. Sets a.pg (gait 0..3), a.ph (beat), a.B (its back), a.fell (feet that just landed). */
export function gallop(a, J, v, dt, out, o) {
  const want = v < (a.gw >= 1 ? 1.9 : 2.3) ? 0 : v < (a.gw >= 2 ? 4.6 : 5.4) ? 1 : v < (a.gw >= 3 ? 10 : 11) ? 2 : 3; a.gw = want; a.pg = a.pg === undefined ? want : a.pg + clamp(want - a.pg, -dt * 2.6, dt * 2.6); const g = clamp(a.pg, 0, 3), L = strideAt(v), was = a.ph ?? Math.random(), ph = a.ph = a.air ? was + dt * .35 : was + dt * v / L, f = ph - Math.floor(ph), T = (i) => { const k = Math.min(2, Math.floor(g)); return mix(LAND[k][i], LAND[k + 1][i], g - k); };
  const w0 = clamp(1 - g, 0, 1), w1 = clamp(1 - Math.abs(g - 1), 0, 1), w2 = clamp(1 - Math.abs(g - 2), 0, 1), w3 = clamp(g - 2, 0, 1), run = w2 + w3, c1 = d => Math.cos(TAU * (f - d)), c2 = d => Math.cos(2 * TAU * (f - d)), slow = smooth(0, 1.2, v);
  a.jump = (a.jump || 0) + ((a.air ? 1 : 0) - (a.jump || 0)) * Math.min(1, dt * 11); const jp = a.jump, up = smooth(-3, 3, a.vy || 0);
  // the trunk rises, falls and rocks
  const y = slow * (w0 * .012 * c2(.12) - w1 * .038 * c2(.21) + w2 * .055 * c1(.9) + w3 * .05 * c1(.88)) - .03 * run - .02 * w1, pitch = slow * (w0 * .012 * c2(.3) + w1 * .008 * c2(.1) + w2 * .075 * c1(.06) + w3 * .055 * c1(.04)) * (1 - jp), bend = clamp(a.w || 0, -1.2, 1.2), flex = slow * (w2 * .09 + w3 * .15) * c1(.93), sway = slow * (w0 * .022 + w1 * .008) * Math.sin(TAU * f), nod = slow * (w0 * .07 * c2(.02) - w2 * .1 * c1(.52) - w3 * .1 * c1(.5));
  set(1, J, sway * .5, J[1][1] + y, J[1][2], pitch, bend * .04, sway); on(1, 0, J); set(0, J, q.x, q.y, q.z, pitch + flex, -bend * .1, sway * 1.6); on(1, 2, J); set(2, J, q.x, q.y, q.z, pitch, bend * .08, -sway * .6);
  const nk = at(NECK, g) * slow + nod + jp * mix(-.35, .12, up); on(2, 3, J); set(3, J, q.x, q.y, q.z, pitch * .4 + nk * .62, bend * .16, 0); on(3, 4, J); set(4, J, q.x, q.y, q.z, pitch * .1 + nk * .85 + .12 * w3, bend * .3, 0); M[22].copy(M[4]); M[23].copy(M[4]);
  const wind = smooth(2, 16, v); on(0, 5, J); set(5, J, q.x, q.y, q.z, -.12 * slow - .72 * wind - .08 * c1(.3) * run - .3 * jp + pitch, 0, Math.sin(TAU * f) * .09 * slow + Math.sin(ph * 2.1) * .05);
  a.fell = 0;
  for (const [b, n] of LEGS) {
    const fore = n & 1, t0 = T(n), duty = Math.min(at(DUTY, g), (fore ? 1.12 : 1.2) / L), S = duty * L, mid = fore ? -.24 : mix(.64, .54, w3), u = ((f - t0) % 1 + 1) % 1, prev = ((was - Math.floor(was) - t0) % 1 + 1) % 1; if (!a.air && v > .4 && u < prev && prev - u > .5) { a.fell++; a.fx = J[b][0]; a.fz = mid - S / 2; }
    const toe0 = fore ? -.17 : .58, FJ = J[b + 3]; let ty = 0, tz, th; if (u < duty) { const s = u / duty; tz = mid - S / 2 + S * s; th = -1.0 * smooth(.68, 1, s) * slow; } else { const s = (u - duty) / (1 - duty), e = s * s * (3 - 2 * s); tz = mid + S / 2 - S * (e * 1.06 - .06 * smooth(.8, 1, s)); ty = at(LIFT, g) * (fore ? 1.15 : 1) * Math.sin(Math.PI * s ** .8) * slow; th = s < .35 ? mix(-1.0, fore ? -1.75 : -1.45, smooth(0, .35, s)) : mix(fore ? -1.75 : -1.45, .16, smooth(.35, .84, s)) - .16 * smooth(.84, 1, s); th *= mix(.55, 1, clamp(g, 0, 1)); }
    // fetlock from the toe: the heel lifts first and the hoof rolls over its tip
    const cy = FJ[1], cz = FJ[2] - toe0, C = Math.cos(th), Sn = Math.sin(th); let fy = ty + cy * C - cz * Sn, fz = tz + cy * Sn + cz * C; fy = Math.max(fy, .1);
    if (jp > .01) { const [jy, jz, jt] = fore ? up > .5 ? [.78, -.42, -1.7] : [mix(.36, .78, up * 2), mix(-.72, -.42, up * 2), mix(-.1, -1.7, up * 2)] : [mix(.62, .5, up), mix(.62, 1.42, up), mix(-1.3, -1, up)]; fy = mix(fy, jy, jp); fz = mix(fz, jz, jp); th = mix(th, jt, jp); }
    // shoulder blade or thigh swings first; if the leg still cannot reach, it swings further
    const base = fore ? 2 : 0, ry = fore ? 1.5 : J[b][1], rz = fore ? -.26 : J[b][2]; q.set(J[b][0], ry, rz).applyMatrix4(M[base]); const px = q.x, py = q.y, pz = q.z, K = J[b + 1], H = J[b + 2], A = Math.hypot(H[1] - K[1], H[2] - K[2]), B = Math.hypot(FJ[1] - H[1], FJ[2] - H[2]), ky = K[1] - ry, kz = K[2] - rz, fold = u < duty ? 0 : Math.sin(Math.PI * (u - duty) / (1 - duty)); let sw = fore ? (pz + .06 - fz) * .42 + fold * .1 : (pz - .02 - fz) * .55 + fold * .28, ey, ez, D;
    const line = Math.PI * 2 + ang(fy - py, fz - pz) - ang(ky, kz); let to = Math.atan2(Math.sin(line), Math.cos(line)); for (let i = 0; i <= 6; i++) { const s = mix(sw, to, i / 6), c = Math.cos(s), n2 = Math.sin(s); ey = py + ky * c - kz * n2; ez = pz + ky * n2 + kz * c; D = Math.hypot(fy - ey, fz - ez); if (D < (A + B) * .997 || i === 6) { sw = s; break; } }
    const d = clamp(D, Math.abs(A - B) + .02, (A + B) * .998), h = Math.acos(clamp((A * A + d * d - B * B) / (2 * A * d), -1, 1)), aim = ang(fy - ey, fz - ez), k1 = aim + (fore ? h : -h), hy = ey + Math.cos(k1) * A, hz = ez + Math.sin(k1) * A, k2 = ang(fy - hy, fz - hz), ny = hy + Math.cos(k2) * B, nz = hz + Math.sin(k2) * B;
    const E0 = J[b]; { M[b].makeRotationX(sw); p.set(E0[0], ry, rz).applyMatrix4(M[b]); M[b].setPosition(px - p.x, py - p.y, pz - p.z); } set(b + 1, J, px, ey, ez, k1 - ang(H[1] - K[1], H[2] - K[2])); set(b + 2, J, px, hy, hz, k2 - ang(FJ[1] - H[1], FJ[2] - H[2])); set(b + 3, J, px, ny, nz, th);
  }
  for (let i = 0; i < 24; i++) { const e = M[i].elements, k = o + i * 12; for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) out[k + r * 4 + c] = e[c * 4 + r]; }
}
