"""Workshop script, not part of the game: builds a new Arjuna on one of the bodies and takes his picture.
blender -b --factory-startup -P tools/blender/hero.py -- <1|2|3> build, and then: -- <1|2|3> <full|bust|face|back> <out.jpg> [width] [samples]"""
import bpy, json, sys, os, math, random
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); WORK = os.path.join(ROOT, '.blender')
PAR = [-1, 0, 1, 2, 3, 4, 3, 6, 7, 8, 3, 10, 11, 12, 0, 14, 15, 16, 0, 18, 19, 20]; TAU = math.tau
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); mix = lambda a, b, t: a + (b - a) * t
def srgb(h): c = np.array([(h >> 16 & 255), (h >> 8 & 255), h & 255]) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
GOLD, PALE, BRONZE = srgb(0xe2a83a), srgb(0xf2cf7a), srgb(0x7e5836); RUBY, EMER, PEARL = srgb(0xa80f1e), srgb(0x0b7a4a), srgb(0xf4ecdc)

class Body:
    def __init__(s, n):
        d = json.load(open(f'{WORK}/body{10 + n}.json')); q = d['parts']['skin']; s.J = np.array([[-j[0], j[2], j[1]] for j in d['J']]); s.fing = d['fing']; s.P = np.array(q['p']).reshape(-1, 3); s.U = np.array(q['u']).reshape(-1, 2); s.I = np.array(q['i']).reshape(-1, 3); s.C = np.array(q['c']).reshape(-1, 4)
        b = np.array(q['b']).reshape(-1, 4).astype(int); w = np.array(q['w']).reshape(-1, 4); s.W = np.zeros((len(s.P), 28)); np.add.at(s.W, (np.arange(len(s.P))[:, None], np.minimum(b, 27)), w); s.W /= s.W.sum(1, keepdims=True); s.eye = s.C[:, 1] > .5
        s.kd = KDTree(len(s.P)); [s.kd.insert(p, i) for i, p in enumerate(s.P) if not s.eye[i]]; s.kd.balance(); s.dom = s.W.argmax(1); f = s.dom[s.I]
        s.tree = lambda bones: BVHTree.FromPolygons([tuple(p) for p in s.P], [tuple(t) for t, g in zip(s.I.tolist(), np.isin(f, bones).all(1)) if g])
        s.torso = s.tree([0, 1, 2, 3, 4, 14, 18, 6, 10]); s.all = s.tree(list(range(28))); s.headT = s.tree([5]); h = s.P[(s.dom == 5) & (s.P[:, 2] > s.J[5][2] + .03)]; s.hc = np.array([0, (h[:, 1].min() + h[:, 1].max()) / 2 + .012, s.J[5][2] + .075]); s.top = h[:, 2].max()
    def weights(s, V, only=None):
        if not hasattr(s, 'cell'): s.free = np.where(~s.eye)[0]; s.Q = s.P[s.free]; s.cell = True
        lo = V.min(0) - .13; hi = V.max(0) + .13; g = s.free[((s.Q > lo) & (s.Q < hi)).all(1)]; g = g if len(g) > 8 else s.free; Q = s.P[g].astype(np.float32); O = np.zeros((len(V), 28))
        for a in range(0, len(V), 1500): v = V[a:a + 1500].astype(np.float32); d = ((v[:, None] - Q[None]) ** 2).sum(-1); k = np.argpartition(d, 6, 1)[:, :6]; w = 1 / (np.sqrt(np.take_along_axis(d, k, 1)) + .004) ** 2; O[a:a + 1500] = (s.W[g[k]] * (w / w.sum(1, keepdims=True))[..., None]).sum(1)
        if only is not None: m = np.zeros(28); m[only] = 1; O = O * m + 1e-9 * m; O /= O.sum(1, keepdims=True)
        return O
def table(T, axis, A, Z, blur=(1.6, 1.2), last=True, wrap=True):
    """How far the body reaches from an axis, by angle (0 in front, quarter turn to his left) and height, made smooth."""
    R = np.full((len(Z), len(A)), np.nan)
    for i, z in enumerate(Z):
        c = Vector(axis(z))
        for j, a in enumerate(A):
            d = Vector((math.sin(a), -math.cos(a), 0)); h = T.ray_cast(c + d * .45, -d, .45)
            if h[0]: R[i, j] = .45 - h[3]
    for i in range(len(Z)):
        g = ~np.isnan(R[i]); R[i] = np.interp(A, A[g], R[i][g], period=TAU if wrap else None) if g.any() else np.nan
    g = ~np.isnan(R[:, 0]); R = np.stack([np.interp(Z, Z[g], R[g, j]) for j in range(len(A))], 1); return blur2(R, blur, wrap)
def blur2(R, b, wrap):
    for ax, s in ((1, b[0]), (0, b[1])):
        k = int(s * 3) + 1; g = np.exp(-(np.arange(-k, k + 1) / s) ** 2 / 2); g /= g.sum(); m = 'wrap' if ax == 1 and wrap else 'edge'; pad = [(0, 0), (0, 0)]; pad[ax] = (k, k); R = np.apply_along_axis(lambda v: np.convolve(v, g, 'valid'), ax, np.pad(R, pad, mode=m))
    return R
def look(R, A, Z, a, z):
    a = np.mod(np.asarray(a, float) - A[0], TAU) / (A[1] - A[0]); z = np.clip((np.asarray(z, float) - Z[0]) / (Z[1] - Z[0]), 0, len(Z) - 1.001); i, j = z.astype(int), a.astype(int); u, v = z - i, a - j; n = len(A); return (R[i, j % n] * (1 - v) + R[i, (j + 1) % n] * v) * (1 - u) + (R[i + 1, j % n] * (1 - v) + R[i + 1, (j + 1) % n] * v) * u

class Kit:
    """Everything he wears: grids and small things, with colour, shine and the bones they follow."""
    def __init__(s, B): s.B = B; s.parts = []
    def add(s, V, F, col, met=0., rgh=.5, w=None, only=None, mat='wear', uv=None, thick=0):
        V = np.asarray(V, float).reshape(-1, 3); n = len(V); s.parts.append(dict(V=V, F=F, col=np.broadcast_to(col, (n, 3)).copy(), met=np.broadcast_to(met, n).copy(), rgh=np.broadcast_to(rgh, n).copy(), W=s.B.weights(V, only) if w is None else (np.eye(28)[w][None].repeat(n, 0) if np.isscalar(w) else w), mat=mat, uv=uv, thick=thick))
    def grid(s, X, col, closed=False, **k):
        """X: rows by columns by 3. closed: the columns run round."""
        r, c = X.shape[:2]; F = []; 
        for i in range(r - 1):
            for j in range(c if closed else c - 1): j2 = (j + 1) % c; F.append((i * c + j, i * c + j2, (i + 1) * c + j2, (i + 1) * c + j))
        u, v = np.meshgrid(np.linspace(0, 1, c), np.linspace(0, 1, r)); uv = k.pop('uv', None)
        for q in ('met', 'rgh'):
            if q in k and np.ndim(k[q]) > 1: k[q] = np.broadcast_to(k[q], (r, c)).reshape(-1)
        s.add(X, F, np.broadcast_to(col, (r, c, 3)).reshape(-1, 3) if np.ndim(col) == 3 else col, uv=uv if uv is not None else np.stack([u, v], -1).reshape(-1, 2), **k)
    def tube(s, L, r, col, seg=8, ends=True, closed=False, **k):
        L = np.asarray(L, float); n = len(L); r = np.broadcast_to(r, n); T = np.roll(L, -1, 0) - np.roll(L, 1, 0)
        if not closed: T[0] = L[1] - L[0]; T[-1] = L[-1] - L[-2]
        T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.zeros_like(T); u = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0])
        for i in range(n): u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u) + 1e-9; N[i] = u
        M = np.cross(T, N); a = np.arange(seg) / seg * TAU; X = L[:, None] + (N[:, None] * np.cos(a)[None, :, None] + M[:, None] * np.sin(a)[None, :, None]) * r[:, None, None]
        if closed: X = np.concatenate([X, X[:1]])
        s.grid(X, col, closed=True, **k)
    def ball(s, c, r, col, sc=(1, 1, 1), seg=10, **k):
        t = np.linspace(0, math.pi, seg // 2 + 2)[:, None]; a = np.arange(seg)[None] / seg * TAU; X = np.stack([np.sin(t) * np.cos(a) * sc[0], np.sin(t) * np.sin(a) * sc[1], np.cos(t) * np.ones_like(a) * sc[2]], -1) * r + np.asarray(c); s.grid(X, col, closed=True, **k)
    def gem(s, c, r, col, out, w=None): out = np.asarray(out, float); out /= np.linalg.norm(out); s.ball(c, r * 1.42, GOLD, met=1., rgh=.24, w=w, seg=14); s.ball(np.asarray(c) + out * r * .85, r, col, met=0., rgh=.06, w=w, mat='gem', seg=14)
def resample(L, n): L = np.asarray(L, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, L[:, k]) for k in range(3)], 1)
def spline(P, n):
    P = np.asarray(P, float); o = []; m = len(P) - 1
    for t in np.linspace(0, m - 1e-6, n): k = int(t); u = t - k; a, b, c, d = P[max(0, k - 1)], P[k], P[k + 1], P[min(m, k + 2)]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o)

LOOKS = {1: dict(silk=0xf3ead6, edge=0xd8a038, sash=0xb3161f, wrap=0xc4242a, metal='gold', plate='collar', hair='loose', crown='diadem', gem=RUBY),
         2: dict(silk=0x6e1420, edge=0xcf9a3a, sash=0x2a1a14, wrap=0x8a1a22, metal='bronze', plate='full', hair='half', crown='none', gem=EMER),
         3: dict(silk=0xe9a93a, edge=0xf6e2a0, sash=0xf4ecda, wrap=0xf4ecda, metal='gold', plate='sun', hair='knot', crown='kirita', gem=RUBY)}

def dress(B, K, o):
    J = B.J; A = np.linspace(-math.pi, math.pi, 97)[:-1]; Z = np.arange(.84, 1.60, .012); yc = lambda z: float(np.interp(z, [.8, 1.0, 1.2, 1.4, 1.56], [.005, .0, -.01, .0, .012])); R = table(B.torso, lambda z: (0, yc(z), z), A, Z); rad = lambda a, z: look(R, A, Z, a, z); on = lambda a, z, off=0.: np.stack([np.sin(a) * (rad(a, z) + off), np.vectorize(yc)(z) - np.cos(a) * (rad(a, z) + off), np.broadcast_to(z, np.shape(a))], -1)
    metal = GOLD if o['metal'] == 'gold' else BRONZE; silk, edge = srgb(o['silk']), srgb(o['edge']); zw = J[0][2] + .055
    # ---- the silk dhoti: a full leg for each side, folds falling from the waist, a gold border at the hem
    for s, hip, knee, foot in ((1, 14, 15, 16), (-1, 18, 19, 20)):
        if J[hip][0] * s < 0: s = -s
        T = B.tree([0, 1, hip, knee, foot]); ax = lambda z, h=J[hip], k=J[knee], f=J[foot]: (np.interp(z, [f[2], k[2], h[2], h[2] + .12], [f[0], k[0], h[0] * .92, h[0] * .62]), np.interp(z, [f[2], k[2], h[2], h[2] + .12], [f[1], k[1], h[1], .0]), z); z0, z1 = J[foot][2] + .035, zw; zz = np.arange(z0 - .02, z1 + .03, .018); r = table(T, ax, A, zz, (5.0, 8.0)); n, m = 110, 150; t = np.linspace(0, 1, n)[:, None]; a = (np.arange(m) / m * TAU - math.pi)[None]; z = mix(z1, z0, t) * np.ones_like(a) + .012 * np.sin(a * 3 + s) * sm(.9, 1, t); base = look(r, A, zz, a, z)
        inner = np.clip(-np.sin(a) * s, 0, 1); ease = .012 + .040 * sm(.05, .55, t) - .012 * sm(.8, 1, t); ph = a * 9 + 3.2 * t * np.sin(a + .6 * s) + 1.3 * np.sin(a * 2 + s) + 2.2 * np.sin(t * 5 + a); fold = (1 - np.abs(np.sin(ph * .5)) ** .75); fine = .5 + .5 * np.sin(a * 31 + t * 9 + 2 * np.sin(a * 3)); swag = np.sin(t * 34 + a * 2.2 * s + 1.5 * np.sin(a * 2)) * sm(.42, .55, t) * sm(.80, .66, t); d = ease * (1 - .55 * inner * sm(.05, .4, t)) + fold * mix(.004, .020, sm(.05, .6, t)) + fine * .0025 * sm(.1, .4, t) + swag * .0045
        rr = base + d; c = np.array([ax(q) for q in z[:, 0]]); X = np.stack([c[:, 0:1] + np.sin(a) * rr, c[:, 1:2] - np.cos(a) * rr, z], -1); hem = t * np.ones_like(a); e = (hem > .945) | ((hem > .915) & (hem < .926)); col = np.where(e[..., None], edge, silk) * (1 - .10 * (1 - fold))[..., None]; K.grid(X, col, closed=True, met=np.where(e, .75, 0.), rgh=np.where(e, .34, .40), only=[0, hip, knee, foot], mat='silk')
        # an anklet
        c = np.array(ax(z0 + .005)); K.tube([c + [math.sin(q) * .050, -math.cos(q) * .058, -.004] for q in np.linspace(0, TAU, 40)[:-1]], .0065, metal, closed=True, met=1., rgh=.25, w=foot)
    # the fan of pleats in front, and the loose end of the sash at his left hip
    def fall(x0, w0, w1, za, zb, y0, n, col, seed, tilt=0., border=.05, bones=(0, 14, 18), depth=.013):
        t = np.linspace(0, 1, 70)[:, None]; u = np.linspace(-1, 1, 120)[None]; pl = np.sin(u * n * math.pi + seed); w = mix(w0, w1, sm(0, 1, t) ** .8); x = x0 + u * w / 2 + tilt * t + .006 * np.sin(t * 6 + u * 3); z = mix(za, zb, t) - .03 * (1 - np.abs(u)) * t + .008 * pl * sm(.8, 1, t); y = y0 - .012 * np.sin(np.clip(t * 1.4, 0, 1) * math.pi) - pl * mix(.35, 1, t) * depth + .02 * u * u + .012 * np.sin(t * 5 + seed); e = (t * np.ones_like(u) > 1 - border) | ((t * np.ones_like(u) > 1 - border * 1.8) & (t * np.ones_like(u) < 1 - border * 1.45)); c = np.where(e[..., None], edge, col) * (.86 + .14 * (.5 + .5 * pl))[..., None]; K.grid(np.stack([x, y, z * np.ones_like(u)], -1), c, met=np.where(e, .75, 0.), rgh=np.where(e, .34, .4), only=list(bones), mat='silk')
    front = lambda x, z: float(yc(z) - rad(math.atan2(x, .15), z)); fall(0, .13, .25, zw - .01, J[15][2] - .16, front(0, zw) - .045, 9, silk, .4); fall(.105, .075, .13, zw - .01, J[15][2] - .02, front(.1, zw) - .040, 4, srgb(o['sash']), 1.1, .035, .06, (0, 14)); fall(.150, .06, .10, zw - .01, J[15][2] + .10, front(.13, zw) - .030, 3, srgb(o['sash']), 2.1, .05, .07, (0, 14))
    # the sash round the waist, and the golden belt over it
    a = np.linspace(-math.pi, math.pi, 161)[:-1][None]; t = np.linspace(0, 1, 40)[:, None]; z = mix(zw - .055, zw + .085, t) + .010 * np.sin(a * 1 + .6); f = np.abs(np.sin(t * 5.2 * math.pi + np.sin(a * 2 + 1) * .9 + a * .7)) ** .8; X = on(a * np.ones_like(t), z, .012 + .016 * np.sin(np.clip(t, 0, 1) * math.pi) ** .5 + .009 * f); K.grid(X, srgb(o['sash']) * (.72 + .28 * f)[..., None], closed=True, rgh=.42, only=[0, 1, 14, 18], mat='silk')
    def ring(z0, z1, off, n=22, bulge=.006, pat=None, amp=.0016, col=metal, rgh=.27, tilt=0.):
        t = np.linspace(0, 1, n)[:, None]; aa = np.linspace(-math.pi, math.pi, 241)[:-1][None]; z = mix(z0, z1, t) + tilt * np.cos(aa); p = pat(aa, t) if pat else 0.; X = on(aa * np.ones_like(t), z, off + bulge * np.sin(t * math.pi) ** .5 + amp * p); K.grid(X, col * (.80 + .20 * np.clip(p, 0, 1))[..., None] if pat else col, closed=True, met=1., rgh=rgh, only=[0, 1])
    petals = lambda a, t: np.clip(1.25 - (np.abs(((a * 15 / math.pi) % 1) - .5) * 2.6) ** 2 - ((t - .5) * 2.4) ** 2, 0, 1); ring(zw - .004, zw + .042, .036, pat=petals, amp=.0045, tilt=-.006)
    for q in (-.006, .044): L = on(np.linspace(-math.pi, math.pi, 121)[:-1], np.full(120, zw + q) - .006 * np.cos(np.linspace(-math.pi, math.pi, 121)[:-1]), .041); K.tube(L, .0045, PALE if o['metal'] == 'gold' else GOLD, closed=True, met=1., rgh=.22, only=[0, 1])
    c = on(np.array([0.]), np.array([zw + .013]), .050)[0]; K.ball(c, .040, metal, (1, .32, 1), 28, met=1., rgh=.24, w=0); [K.ball(c + [math.cos(q) * .040, -.004, math.sin(q) * .040], .0062, PALE, met=1., rgh=.2, w=0) for q in np.arange(14) / 14 * TAU]; K.gem(c + [0, -.012, 0], .015, o['gem'], (0, -1, 0), 0)
    for k in range(3): # chains that swing from the belt
        for s in (-1, 1): a0, a1 = s * (.22 + k * .34), s * (.22 + (k + 1) * .34); u = np.linspace(0, 1, 26); L = on(mix(a0, a1, u), zw - .006 - (.035 + .008 * k) * np.sin(u * math.pi) - .004, .050 + .010 * np.sin(u * math.pi)); [K.ball(p, .0040, PALE, met=1., rgh=.2, w=0, seg=6) for p in L]
    # ---- the chest: armour or a broad collar
    neck = J[4][2]; pit = J[3][2] + .015 if J[3][2] < 1.36 else 1.315
    def plate(top, bot, off, pat, col, n=(110, 260), rgh=.27, arc=None, under=.004, bones=(1, 2, 3, 6, 10, 4)):
        aa = (np.linspace(-math.pi, math.pi, n[1] + 1)[:-1] if arc is None else np.linspace(*arc, n[1]))[None]; t = np.linspace(0, 1, n[0])[:, None]; z = mix(bot(aa), top(aa), t); h, c, r = pat(aa, z, t); edgef = np.minimum(t, 1 - t) * n[0]; X = on(aa * np.ones_like(t), z, off + h); K.grid(X, c, closed=arc is None, met=1., rgh=r, only=list(bones), thick=.004)
        for q in (0., 1.): L = X[0 if q == 0 else -1]; K.tube(L, .0052, PALE if o['metal'] == 'gold' else GOLD, closed=arc is None, met=1., rgh=.2, only=list(bones))
        return X
    top = lambda a: neck - .062 - .055 * np.exp(-(a / .42) ** 2) - (neck - .062 - pit) * np.exp(-((np.abs(a) - 1.52) / .40) ** 4) + .030 * (np.abs(a) > 2.2) * sm(2.2, 2.7, np.abs(a)); sunz = pit + .035
    def engraved(a, z, t):
        x = np.sin(a) * rad(a, z); zz = z; r = np.hypot(x, (zz - sunz)); th = np.arctan2(x, zz - sunz); fr = np.cos(a) > 0; sun = np.where(fr, np.clip(1 - np.abs(r - .052) / .006, 0, 1) + np.clip(1 - r / .036, 0, 1) ** .5 * 1.2 + (r > .058) * (r < .125) * np.clip(np.cos(th * 16) * 1.6 - (r - .058) / .067 * 1.5 + .35, 0, 1), 0); v = np.sin(x * 95 + 2.4 * np.sin(zz * 48)) * np.sin(zz * 88 + 2.4 * np.sin(x * 52)); vine = np.clip(v * 2.2 - .5, 0, 1) * (np.where(fr, r, 1) > .13); b = ((t < .07) | (t > .93)); bead = np.clip(1.1 - ((np.abs(((a * 38 / math.pi) % 1) - .5) * 2.3) ** 2 + ((np.where(t < .5, t, 1 - t) - .035) * 34) ** 2), 0, 1) * b; h = np.where(b, bead * .0035, sun * .0042 + vine * .0022); k = np.clip(np.where(b, bead, np.maximum(sun, vine)), 0, 1); return h, metal * (.52 + .55 * k)[..., None], .34 - .10 * k
    def scales(a, z, t):
        v = z * 34; row = np.floor(v); u = a * 11 + (row % 2) * .5; fu = (u % 1 - .5) * 2; fv = v % 1; e = 1 - (np.abs(fu) ** 2.2 + (1 - fv) ** 2.0 * .9); s = np.clip(e, 0, 1); chest = 0 * z; h1, c1, r1 = engraved(a, z, t); mid = np.zeros_like(z) > 1; h = np.where(mid, .006, mix(.0065 * s + .001, h1, chest)); dark = srgb(0x6a3f1e); c = mix(mix(dark, metal, np.clip(s * 1.6 - .25, 0, 1)[..., None]), c1, chest[..., None]); return h, np.where(mid[..., None], GOLD, c), mix(.36, r1, chest)
    if o['plate'] == 'full': plate(top, lambda a: zw + .078 + 0 * a, .016, scales, metal, (190, 420))
    if o['plate'] == 'sun': plate(top, lambda a: pit - .085 - .030 * np.exp(-(a / .5) ** 2) + 0 * a, .016, engraved, metal, (150, 420))
    if o['plate'] == 'collar':
        def lotus(a, z, t): q = (np.abs(((a * 14 / math.pi) % 1) - .5) * 2); p = np.clip(1.15 - q ** 2 * 1.4 - (np.abs(t - .36) * 2.3) ** 2, 0, 1); b = np.clip(1 - np.abs(t - .80) / .05, 0, 1) * (.5 + .5 * np.cos(a * 60)); k = np.clip(p + b, 0, 1); return .0048 * p + .003 * b, metal * (.58 + .5 * k)[..., None], .30 - .08 * k
        plate(lambda a: neck - .020 - .030 * np.exp(-(a / .5) ** 2) + .012 * np.cos(a * 2), lambda a: neck - .115 - (neck - .115 - pit + .045) * np.exp(-(a / .95) ** 4) + .028 * np.exp(-((np.abs(a) - 1.55) / .45) ** 2), .014, lotus, metal, (80, 360)); L = on(np.linspace(-.95, .95, 9), neck - .110 - .078 * np.exp(-(np.linspace(-.95, .95, 9) / .62) ** 2) + .012, .026); [K.gem(p, .0075 if i != 4 else .013, o['gem'] if i % 2 == 0 else EMER, (math.sin(q), -math.cos(q), 0), 3) for i, (p, q) in enumerate(zip(L, np.linspace(-.95, .95, 9)))]
    # necklaces
    def chain(low, w, r, col=PALE, off=.022, drop=None):
        q = np.linspace(-1.35, 1.35, 90); x = np.sin(q) * w; z = neck - .035 - (neck - .035 - low) * np.cos(q) ** .85; L = np.array([on(np.array([math.atan2(X, .115)]), np.array([Zz]), off)[0] for X, Zz in zip(x, z)]); L = resample(L, int(np.linalg.norm(np.diff(L, axis=0), axis=1).sum() / (r * 1.9))); [K.ball(p, r, col, met=0. if col is PEARL else 1., rgh=.18, only=[3, 2], seg=8) for p in L]; b = L[L[:, 2].argmin()]
        if drop is not None: K.ball(b + [0, -.004, -.028], .024, metal, (1, .35, 1.1), 24, met=1., rgh=.22, only=[3, 2]); K.gem(b + [0, -.010, -.028], .0105, drop, (0, -1, 0), 3)
    if o['plate'] == 'collar': chain(neck - .150, .085, .0050, PEARL, .030, o['gem'])
    else: chain(neck - .135, .088, .0050, PEARL, .034, o['gem'])
    # ---- arms: guards for the shoulders, armlets with a crest, engraved bracers
    for s, up, el, wr in ((1, 7, 8, 9), (-1, 11, 12, 13)):
        T = B.tree([up, el, wr, 6 if up == 7 else 10, 3]); a0, b0, c0 = J[up], J[el], J[wr]
        def limb(p, q, bones):
            d = (q - p) / np.linalg.norm(q - p); X = np.cross(d, [0, 1, 0]); X /= np.linalg.norm(X); X = X if X[0] * p[0] > 0 else -X; Y = np.cross(d, X); Y = Y if Y[1] < 0 else -Y; l = np.linalg.norm(q - p); TT = B.tree(bones); Aa = np.linspace(-math.pi, math.pi, 49)[:-1]; S = np.linspace(-.25, 1.05, 50); Rr = np.full((50, 48), np.nan)
            for i, t in enumerate(S):
                c = p + d * l * t
                for j, g in enumerate(Aa): e = X * math.cos(g) + Y * math.sin(g); h = TT.ray_cast(Vector(c + e * .22), Vector(-e), .22); Rr[i, j] = .22 - h[3] if h[0] else np.nan
                g = ~np.isnan(Rr[i]); Rr[i] = np.interp(Aa, Aa[g], Rr[i][g], period=TAU) if g.sum() > 6 else np.nan
            g = ~np.isnan(Rr[:, 0]); Rr = np.stack([np.interp(S, S[g], Rr[g, j]) for j in range(48)], 1); Rr = blur2(Rr, (1.6, 1.8), True); return lambda t, g, off=0.: (p + d * (l * np.asarray(t))[..., None]) + (X * np.cos(g)[..., None] + Y * np.sin(g)[..., None]) * (look(Rr, Aa, S, g, t) + off)[..., None]
        U = limb(a0, b0, [up, el, 6 if up == 7 else 10]); F = limb(b0, c0, [el, wr]); g = np.linspace(-math.pi, math.pi, 97)[:-1][None]
        if o['plate'] != 'collar': # three curved plates over each shoulder, one on another
            for i in range(3):
                t = np.linspace(0, 1, 26)[:, None]; gg = np.linspace(-1.75, 1.75, 70)[None]; lo = .30 + i * .13 - .10 * (np.abs(gg) / 1.75) ** 2; hi = -.10 + i * .13; tt = mix(hi, lo, t); rib = np.sin(t * math.pi) ** .6; p = np.clip(np.cos(gg * 7) * 1.5 - np.abs(t - .55) * 3, 0, 1); K.grid(U(tt * np.ones_like(gg), gg * np.ones_like(t), .024 - i * .005 + .006 * rib + .003 * p), metal * (.62 + .45 * p)[..., None], met=1., rgh=.28, only=[up, 6 if up == 7 else 10, 3], thick=.003); K.tube(U(lo[0], gg[0], .026 - i * .005), .0042, PALE if o['metal'] == 'gold' else GOLD, met=1., rgh=.2, only=[up, 6 if up == 7 else 10, 3])
        def cuff(L, t0, t1, off, bone, pat, n=26, bulge=.004): t = np.linspace(0, 1, n)[:, None]; p = pat(g, t); K.grid(L(mix(t0, t1, t) * np.ones_like(g), g * np.ones_like(t), off + bulge * np.sin(t * math.pi) ** .5 + .0030 * p), metal * (.60 + .45 * p)[..., None], closed=True, met=1., rgh=.27, only=[bone]); [K.tube(L(np.full(96, q), g[0], off + .002), .0040, PALE if o['metal'] == 'gold' else GOLD, closed=True, met=1., rgh=.2, only=[bone]) for q in (t0, t1)]
        braid = lambda g, t: np.clip(np.sin(g * 10 + t * 9) * np.sin(g * 10 - t * 9) * 2, 0, 1); k0 = .60 if o['plate'] != 'collar' else .44; cuff(U, k0, k0 + .10, .006, up, braid)
        for h, r in ((.0, .016), (.09, .0095), (-.09, .0095)): p = U(np.array([k0 + .05 + h * .2 + (.04 if h else 0)]), np.array([h * 4.]), .012)[0]; out = p - (a0 + (b0 - a0) * k0); K.gem(p, r * .72, o['gem'] if h == 0 else EMER, out, up)
        t = np.linspace(0, 1, 18)[:, None]; u = np.linspace(-1, 1, 15)[None]; wd = np.sin(np.clip(t * .86 + .14, 0, 1) * math.pi) ** .8; X = U(k0 - .015 - t * .17 * np.ones_like(u), u * wd * .42, .011 + .012 * t - .006 * u * u); K.grid(X, metal, met=1., rgh=.24, only=[up], thick=.003)
        vine = lambda g, t: np.clip(np.sin(g * 6 + 3 * np.sin(t * 9)) * np.sin(t * 22 + 2 * np.sin(g * 3)) * 2 - .3, 0, 1); cuff(F, .36, .90, .007, el, vine, 60); cuff(F, .935, .965, .006, el, braid, 8, .002)
    return on, rad, yc, neck, pit, zw

def head(B, K, o, on):
    c = B.hc; dirn = lambda lon, lat: np.stack([np.sin(lon) * np.cos(lat), -np.cos(lon) * np.cos(lat), np.sin(lat)], -1); D = math.pi / 180; A = np.arange(-180, 180, 4) * D; La = np.arange(-60, 91, 4) * D; R = np.zeros((len(La), len(A)))
    for i, l in enumerate(La):
        for j, a in enumerate(A): d = Vector(dirn(a, l)); h = B.headT.ray_cast(Vector(c) + d * .3, -d, .3); R[i, j] = .3 - h[3] if h[0] else np.nan
    m = np.nanmedian(R); R = np.where(np.isnan(R), m, R); raw = R.copy(); R = blur2(R, (1., 1.), True); skull = lambda lon, lat: look(R, A, La, lon, np.clip(lat, La[0], La[-1])); at = lambda lon, lat, off=0.: c + dirn(lon, lat) * (skull(lon, lat) + off)[..., None]; line = lambda lon: np.interp(np.abs(lon) / D, [0, 14, 30, 44, 56, 66, 78, 92, 108, 130, 180], [22, 23, 20, 12, 3, -8, -20, -6, -16, -32, -38]) * D; rng = np.random.default_rng(5)
    # the scalp under the hair
    lon = (np.arange(90) / 90 * TAU - math.pi)[None]; t = np.linspace(0, 1, 26)[:, None]; lat = mix(line(lon) + 5 * D, 90 * D, t); K.grid(at(lon * np.ones_like(t), lat, .004 * sm(0, .15, t)), np.array([.010, .008, .008]), closed=True, rgh=.6, w=5)
    # long hair: from the scalp back over the crown, then down behind the shoulders
    back = lambda x, z: on(np.array([math.atan2(np.clip(x, -.16, .16), -.13)]), np.array([min(z, 1.55)]), .0)[0][1]; tiles = []; nk = B.J[4]; H = []; half = o['hair'] in ('half', 'knot'); knot = c + np.array([0, .060, .100]) if o['hair'] == 'knot' else c + np.array([0, .105, .055])
    def card(P, w, k, tw, tone):
        P = np.asarray(P); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; O = P - np.array([c[0] * 0, c[1] + .015, 0]) * [1, 1, 0]; O[:, 2] = np.where(P[:, 2] > c[2], P[:, 2] - c[2], 0); O -= T * (O * T).sum(1, keepdims=True); O /= np.linalg.norm(O, axis=1, keepdims=True) + 1e-9; S = np.cross(T, O); S = S * math.cos(tw) + O * math.sin(tw); ww = w * (1 - .35 * np.linspace(0, 1, n) ** 2); X = np.stack([P - S * ww[:, None] / 2, P + O * w * .10 * math.cos(tw), P + S * ww[:, None] / 2], 1); u0, u1 = (k * 128 + 5) / 1280, (k * 128 + 123) / 1280; uv = np.stack(np.broadcast_arrays(np.array([u0, (u0 + u1) / 2, u1])[None], (1 - np.linspace(.003, .994, n))[:, None]), -1).reshape(-1, 2); z = X[..., 2].reshape(-1); f = sm(c[2] - .06, nk[2] - .10, z); W = np.zeros((len(z), 28)); W[:, 5] = 1 - f; W[:, 3] = f * f; W[:, 4] = f * (1 - f); H.append((X, uv, W, tone))
    def lock(lon, lat, off, w, k, L, wave, tone):
        ph, ph2 = rng.uniform(0, 6.28, 2); s = 1 if lon >= 0 else -1; al = abs(lon) / D; far = 1 - al / 180; end = s * mix(172, 118, far ** .8) * D * (1 + rng.normal(0, .03)); n1, n2 = 9, 15; P = []
        for i in range(n1): t = i / (n1 - 1); g = mix(lon, end, sm(0, 1, t) ** .9); q = mix(lat, max(lat * .35, -4 * D) if lat > 0 else lat, t) + math.sin(t * math.pi) * (.42 * far + .08) * sm(70 * D, 10 * D, lat); P.append(at(np.array([g]), np.array([q]), off * sm(0, .3, t) + .010 * math.sin(t * math.pi) + .001)[0])
        p = P[-1]; x0, y0 = p[0], p[1]; z1 = L
        for i in range(1, n2 + 1): t = i / n2; z = mix(p[2], z1, t); x = x0 * (1 + .55 * sm(.1, .6, t)) + wave * math.sin(t * 7 + ph) * t + .012 * s * t; yb = back(x, z) + .012 + off * .9; y = mix(y0, max(yb, y0 - .035), sm(0, .42, t)) + wave * .6 * math.cos(t * 6 + ph2) * t; P.append(np.array([x, max(y, yb - .004) if z < 1.52 else y, z]))
        card(P, w, k, rng.normal(0, .22), tone)
    longz = nk[2] - (.30 if o['hair'] != 'knot' else .26); N = [(520, (0, 2), .026, (.002, .010), .010), (430, (2, 5), .026, (.008, .020), .018), (130, (5, 7), .026, (.014, .028), .030)]
    for n, (k0, k1), w, (o0, o1), wave in N:
        for i in range(n):
            lon = rng.uniform(-math.pi, math.pi); lo = line(lon) / D; lat = mix(lo + 1, 86, rng.random() * .12 if i % 3 == 0 else rng.random() ** .85) * D; off = rng.uniform(o0, o1); tone = rng.uniform(.75, 1.25); k = rng.integers(k0, k1 + 1)
            if half and lat > (24 + 10 * math.cos(lon)) * D and abs(lon) < 2.4: # gathered at the crown
                p0 = at(np.array([lon]), np.array([lat]), .001)[0]; P = []; ph = rng.uniform(0, 6)
                for j in range(10): t = j / 9; d = p0 * (1 - t) + knot * t - c; ln = np.linalg.norm(d); d /= ln; lo2, la2 = math.atan2(d[0], -d[1]), math.asin(d[2]); r = skull(np.array([lo2]), np.array([la2]))[0]; P.append(c + d * max(mix(r + .002 + off * .7 * sm(0, .3, t), np.linalg.norm(knot - c), sm(.72, 1, t)), 0))
                card(P, w * .9, k, rng.normal(0, .15), tone); continue
            lock(lon, lat, off, w * rng.uniform(.8, 1.2), k, longz + rng.normal(0, .035), wave, tone)
    for i in range(420): # fine hair along the hairline
        lon = rng.uniform(-math.pi, math.pi); lat = line(lon) + rng.uniform(-2.0, 3) * D; e = lon + (1 if lon > 0 else -1) * rng.uniform(.10, .4); P = [at(np.array([mix(lon, e, t)]), np.array([lat + t * rng.uniform(.10, .34)]), .0006 + .006 * t)[0] for t in np.linspace(0, 1, 7)]; card(P, .010, rng.integers(4, 8), rng.normal(0, .3), 1.)
    if o['hair'] == 'loose': # locks that fall forward over the shoulders
        for i in range(120):
            s = 1 if i % 2 else -1; lon = s * rng.uniform(78, 118) * D; lat = rng.uniform(2, 34) * D; x1 = s * rng.uniform(.088, .135); ze = nk[2] - rng.uniform(.17, .25); ph = rng.uniform(0, 6); of = rng.uniform(.030, .046); P = [at(np.array([mix(lon, s * 112 * D, t)]), np.array([mix(lat, -26 * D, t)]), .008 + .010 * math.sin(t * 3))[0] for t in np.linspace(0, 1, 6)]
            g = lambda z: on(np.array([math.atan2(x1, .12)]), np.array([min(z, nk[2] - .03)]), of)[0]; e = [g(z) for z in np.linspace(nk[2] - .03, ze, 5)]; mid = (P[-1] + e[0]) / 2 + np.array([s * .012, 0, .012]); L = spline(P + [mid] + [np.array([mix(P[-1][0], x1 * 1.0, .5 + .125 * j) , v[1], z]) + np.array([.007 * math.sin(j * 1.6 + ph), 0, 0]) for j, (v, z) in enumerate(zip(e, np.linspace(nk[2] - .03, ze, 5)))], 26); card(L, .020, rng.integers(0, 6), rng.normal(0, .25), rng.uniform(.8, 1.2))
    if half: # the knot itself, bound with gold
        for i in range(150):
            q, w = rng.uniform(0, TAU), rng.normal(0, .5); R0 = (.040 if o['hair'] == 'knot' else .026) * rng.uniform(.85, 1.08); P = [knot + np.array([math.sin(t) * math.cos(q + w * t) * R0, -math.cos(t) * R0 * .55 * (0 if o['hair'] != 'knot' else 0) + math.sin(t) * math.sin(q + w * t) * R0, (.030 - math.cos(t) * R0) if o['hair'] == 'knot' else math.sin(t) * math.sin(q + w * t) * R0]) for t in np.linspace(.15, 3.0, 9)]; card(P, .018, rng.integers(0, 3), 0, 1.)
        a = np.linspace(0, TAU, 40)[:-1]; K.tube(np.stack([knot[0] + np.cos(a) * .036, knot[1] + np.sin(a) * .036, np.full(39, knot[2] + (.004 if o['hair'] == 'knot' else -.012))], 1), .0068, GOLD, closed=True, met=1., rgh=.22, w=5)
        if o['hair'] == 'half':
            for i in range(110): x = rng.normal(0, .035); P = [knot + np.array([x * t * 1.6 + .012 * math.sin(t * 6 + i), .012 + .030 * math.sin(t * 2.2) + .03 * t, -.02 - t * (knot[2] - longz - .03)]) for t in np.linspace(0, 1, 16)]; P = [np.array([p[0], max(p[1], back(p[0], p[2]) + .030) if p[2] < 1.52 else p[1], p[2]]) for p in P]; card(P, .024, rng.integers(0, 5), rng.normal(0, .3), rng.uniform(.8, 1.2))
    X = np.concatenate([h[0].reshape(-1, 3) for h in H]); F = []; o0 = 0; col = []
    for h in H:
        n = h[0].shape[0]; F += [(o0 + i * 3 + j, o0 + i * 3 + j + 1, o0 + i * 3 + j + 4, o0 + i * 3 + j + 3) for i in range(n - 1) for j in (0, 1)]; o0 += n * 3; col.append(np.full((n * 3, 3), .018 * h[3]))
    K.add(X, F, np.concatenate(col), rgh=.38, w=np.concatenate([h[2] for h in H]), mat='hair', uv=np.concatenate([h[1] for h in H]))
    # crowns and jewels of the head
    fr = lambda l: mix(24, 9, sm(0, 100, np.abs(l) / D)) * D
    def band(h, off, pat, amp=.004): a = np.linspace(-math.pi, math.pi, 201)[:-1][None]; t = np.linspace(0, 1, 16)[:, None]; hh = h * (1 + .9 * np.exp(-(a / .30) ** 2)); p = pat(a, t); d = off + .010 * sm(.9, 2.2, np.abs(a)); X = at(a * np.ones_like(t), fr(a) + (t - .5) * hh / skull(a, fr(a)), d + amp * p - .003 * (t * 2 - 1) ** 2); K.grid(X, GOLD * (.68 + .35 * p)[..., None], closed=True, met=1., rgh=.23, w=5, thick=.002)
    def leaf(lon, h, w, off, gem=None): t = np.linspace(0, 1, 16)[:, None]; u = np.linspace(-1, 1, 13)[None]; b = at(np.array([lon]), np.array([fr(lon)]), off)[0]; Xd = np.array([math.cos(lon), math.sin(lon), 0]); Od = np.array([math.sin(lon), -math.cos(lon), 0]); ww = w * np.sin(np.clip(t * .84 + .18, 0, 1) * math.pi) ** .75; r = np.clip(1 - np.abs(np.abs(u) - .62) / .16, 0, 1); X = b + Xd * (u * ww)[..., None] + np.array([0, 0, 1]) * (t * h * np.ones_like(u))[..., None] + Od * (.004 + .012 * t * t - .008 * u * u + .003 * r - .035 * t * h / .1 * .3)[..., None]; K.grid(X, GOLD * (.70 + .35 * r)[..., None], met=1., rgh=.23, w=5, thick=.002); K.ball(b + np.array([0, 0, h * 1.02]) + Od * .004, .0050, PEARL, rgh=.15, w=5); (gem is not None) and K.gem(b + np.array([0, 0, h * .40]) + Od * .009, w * .30, gem, Od, 5)
    dots = lambda a, t: np.clip(1.2 - (np.abs(((a * 24 / math.pi) % 1) - .5) * 2.6) ** 2 - ((t - .5) * 2.6) ** 2, 0, 1)
    if o['crown'] == 'diadem': band(.017, .010, dots); [leaf(l * .27, [.062, .042, .032][abs(l)], [.022, .017, .014][abs(l)], .012, RUBY if l % 2 == 0 else EMER) for l in range(-2, 3)]
    if o['crown'] == 'none': band(.011, .010, dots, .003); K.gem(at(np.array([0.]), np.array([fr(0.)]), .016)[0], .0095, o['gem'], (0, -1, .1), 5)
    if o['crown'] == 'kirita':
        band(.026, .012, dots, .005); [leaf(l * .42, [.095, .070, .056, .046][abs(l)], [.034, .027, .023, .020][abs(l)], .014, RUBY if l % 2 == 0 else EMER) for l in range(-3, 4)]; prof = np.array([[0, .104], [.03, .100], [.06, .092], [.09, .080], [.115, .062], [.135, .048], [.146, .052], [.158, .044], [.178, .028], [.195, .017], [.206, .019], [.216, .011], [.235, .001]]); h = np.linspace(0, .235, 60); r = np.interp(h, prof[:, 0], prof[:, 1]) * .93; a = (np.arange(72) / 72 * TAU)[None]; r = r * np.interp(h, [0, .06], [.95, 1]); b = c + np.array([0, .006, .036]); rib = np.abs(np.cos(a * 8)) ** .7; X = np.stack([b[0] + np.sin(a) * (r[:, None] + .0035 * rib), b[1] - np.cos(a) * (r[:, None] + .0035 * rib) * 1.12, b[2] + h[:, None] * .80 * np.ones_like(a)], -1); K.grid(X, GOLD * (.68 + .34 * rib * np.ones((60, 1)))[..., None], closed=True, met=1., rgh=.22, w=5); K.ball(b + [0, 0, .195], .010, RUBY, rgh=.06, w=5, mat='gem')
    for s in (-1, 1): p = at(np.array([s * 93 * D]), np.array([-30 * D]), .006)[0]; K.ball(p, .0095, GOLD, met=1., rgh=.2, w=5, seg=14); q = np.linspace(0, TAU, 30)[:-1]; K.tube(np.stack([np.full(29, p[0] + s * .002), p[1] + np.sin(q) * .015, p[2] - .021 + np.cos(q) * .017], 1), .0030, GOLD, closed=True, met=1., rgh=.2, w=5); K.ball(p + [s * .002, 0, -.044], .0058, PEARL, rgh=.12, w=5)
    b = [B.hc[0], None, None]; t = B.headT # tilak
    L = [t.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))[0] for x, z in [(0, c[2] - .004 + q * .030) for q in np.linspace(0, 1, 14)]]; K.tube([np.array(p) + [0, -.0006, 0] for p in L if p], [.0021 * (1 - .55 * abs(q * 2 - 1.1)) for q in np.linspace(0, 1, 14)][:len([p for p in L if p])], srgb(0xb0140f), rgh=.7, w=5)

def arms(B, K, o):
    # the quiver on his back, its strap, and the Gandiva
    J = B.J; lo, hi = np.array([.10, .175, J[1][2] + .03]), np.array([-.13, .150, J[4][2] + .055]); d = hi - lo; l = np.linalg.norm(d); d /= l; X = np.cross(d, [0, 1, 0]); X /= np.linalg.norm(X); Y = np.cross(d, X); a = (np.arange(48) / 48 * TAU)[None]; t = np.linspace(0, 1, 90)[:, None]; r = mix(.040, .060, t); st = np.clip(1 - np.abs(((t * 5) % 1) - .5) * 9, 0, 1) + (t > .93) + (t < .05); p = np.clip(np.sin(a * 5 + 5 * np.sin(t * 18)) * np.sin(t * 60 + 2 * np.sin(a * 3)) * 2 - .2, 0, 1) * (st < .5); rr = r + .004 * np.clip(st, 0, 1) + .002 * p; G = lo + d * (t * l)[..., None] + (X * np.cos(a)[..., None] + Y * np.sin(a)[..., None]) * rr[..., None]; hide = srgb(0x4a1f16); K.grid(G, np.where((st > .5)[..., None], GOLD, mix(hide, GOLD, .55 * p[..., None])), closed=True, met=np.where(st > .5, 1., .6 * p), rgh=.36, w=3); K.ball(lo, .041, GOLD, met=1., rgh=.25, w=3, seg=20); K.tube(np.array([hi + (X * math.cos(q) + Y * math.sin(q)) * .062 for q in np.linspace(0, TAU, 50)[:-1]]), .0055, PALE, closed=True, met=1., rgh=.2, w=3); rng = random.Random(3)
    for i in range(13):
        q, e = rng.uniform(0, TAU), rng.uniform(0, .042); b = hi + (X * math.cos(q) + Y * math.sin(q)) * e; u = d + (X * rng.uniform(-1, 1) + Y * rng.uniform(-1, 1)) * .05; h = rng.uniform(.13, .19); K.tube([b - u * .1, b + u * h], .0030, srgb(0xc09058), seg=6, w=3, rgh=.5); f0 = b + u * (h - .085)
        for k in range(3): v = X * math.cos(q + k * 2.094) + Y * math.sin(q + k * 2.094); s = np.linspace(0, 1, 9)[:, None]; w = np.linspace(0, 1, 4)[None]; F = f0 + u * (s * .078 + w * .010)[..., None] + v * (.003 + w * .017 * np.sin(np.clip(s * .9 + .1, 0, 1) * math.pi) ** .45)[..., None]; K.grid(F, np.where((s * np.ones_like(w) > .72)[..., None], srgb(0xb8242a), srgb(0xf2ead8)), rgh=.7, w=3)
def bow(at_, up, front):
    """The Gandiva: where the hand is, the way it stands, and which way it looks."""
    k = 1.0; up = np.asarray(up, float); up /= np.linalg.norm(up); front = np.asarray(front, float); front -= up * (front @ up); front /= np.linalg.norm(front); half = [(0, 0), (.10, -.005), (.24, .035), (.42, .010), (.58, -.075), (.72, -.150), (.82, -.165), (.90, -.120), (.955, -.055)]; P = [(-z, y) for z, y in half[::-1]] + half[1:]; L = spline([np.asarray(at_) + up * z * k + front * y for z, y in P], 170); t = np.linspace(-1, 1, 170); q = np.abs(t); r = np.interp(q, [0, .07, .10, .30, .60, .85, 1], [.0135, .0135, .0185, .0170, .0135, .0095, .0060]) + .0035 * (np.abs((q * 9) % 1 - .5) < .07) * (q > .1); return L, r, q

def pose(B, V, W, ang):
    J = B.J; M = [None] * 28; R = lambda ax, a: np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]) if ax == 'x' else np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]) if ax == 'y' else np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    G = [None] * 22; T = [None] * 22
    for i in range(22):
        r = np.eye(3)
        for ax, a in ang.get(i, []): r = R(ax, a) @ r
        p = PAR[i]
        if p < 0: G[i], T[i] = r, J[i]
        else: G[i], T[i] = G[p] @ r, G[p] @ (J[i] - J[p]) + T[p]
    for i in range(22): M[i] = (G[i], T[i] - G[i] @ J[i])
    for h, hand in ((0, 9), (1, 13)):
        f = B.fing[h] if B.fing and B.fing[h] else None; k = 24 + h * 2
        if not f: M[k] = M[k + 1] = M[hand]; continue
        cv = lambda q: np.array([-q[0], q[2], q[1]]); b0, b1, ax = cv(f[0]), cv(f[1]), -cv(f[2]); c = ang.get('curl', (.3, .3))[h]; g, tr = G[hand], T[hand]; jp = J[hand]
        def turn(a): x = ax / np.linalg.norm(ax); Kx = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]]); return np.eye(3) + math.sin(a) * Kx + (1 - math.cos(a)) * Kx @ Kx
        g1 = g @ turn(c); t1 = g @ (b0 - jp) + tr; g2 = g1 @ turn(c * 1.25); t2 = g1 @ (b1 - b0) + t1; M[k] = (g1, t1 - g1 @ b0); M[k + 1] = (g2, t2 - g2 @ b1)
    M[22], M[23] = M[9], M[13]; O = np.zeros_like(V)
    for i in range(28): w = W[:, i:i + 1]; (w > 0).any() and O.__iadd__(w * (V @ M[i][0].T + M[i][1]))
    return O, G, T

# ---------- materials and the picture
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); return m, t, b
def attr(t, name): n = t.nodes.new('ShaderNodeAttribute'); n.attribute_name = name; return n
def bump(t, b, scale, strength, dist=.0006, detail=3):
    n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; g = t.nodes.new('ShaderNodeTexCoord'); t.links.new(g.outputs['Object'], n.inputs['Vector']); u = t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = strength; u.inputs['Distance'].default_value = dist; t.links.new(n.outputs[0], u.inputs['Height']); t.links.new(u.outputs['Normal'], b.inputs['Normal'])
def materials(n):
    M = {}
    for k in ('wear', 'silk', 'gem'):
        m, t, b = nodes(k); t.links.new(attr(t, 'col').outputs['Color'], b.inputs['Base Color']); a = attr(t, 'phys'); s = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(a.outputs['Color'], s.inputs[0]); t.links.new(s.outputs[0], b.inputs['Metallic']); t.links.new(s.outputs[1], b.inputs['Roughness'])
        if k == 'silk': b.inputs['Sheen Weight'].default_value = .35; b.inputs['Sheen Roughness'].default_value = .35; bump(t, b, 900, .12, .0004)
        if k == 'wear': bump(t, b, 260, .10, .0006)
        if k == 'gem': b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .03
        M[k] = m
    m, t, b = nodes('skin'); im = lambda f, d=False: (lambda x: (setattr(x.colorspace_settings, 'name', 'Non-Color') if d else None, x)[1])(bpy.data.images.load(f'{WORK}/{f}')); c = t.nodes.new('ShaderNodeTexImage'); c.image = im(f'skin{10 + n}.webp'); h = t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = [.90, .98, 1.0][n - 1]; h.inputs['Value'].default_value = [1.12, .90, .70][n - 1]; t.links.new(c.outputs[0], h.inputs['Color']); t.links.new(h.outputs[0], b.inputs['Base Color']); r = t.nodes.new('ShaderNodeTexImage'); r.image = im(f'relief{10 + n}.webp', True); nm = t.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = .35; t.links.new(r.outputs[0], nm.inputs['Color']); t.links.new(nm.outputs[0], b.inputs['Normal']); b.inputs['Subsurface Weight'].default_value = .16; b.inputs['Subsurface Radius'].default_value = (.010, .004, .0025); b.inputs['Subsurface Scale'].default_value = 1; b.inputs['Roughness'].default_value = .46; M['skin'] = m
    m, t, b = nodes('eye'); c2 = t.nodes.new('ShaderNodeTexImage'); c2.image = c.image; g2 = t.nodes.new('ShaderNodeGamma'); g2.inputs[1].default_value = 1.35; t.links.new(c2.outputs[0], g2.inputs[0]); t.links.new(g2.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .12; b.inputs['Specular IOR Level'].default_value = .35; b.inputs['Coat Weight'].default_value = .25; M['eye'] = m
    m, t, b = nodes('hair'); c = t.nodes.new('ShaderNodeTexImage'); c.image = im('locks.png', True); mu = t.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; t.links.new(attr(t, 'col').outputs['Color'], mu.inputs[6]); ga = t.nodes.new('ShaderNodeGamma'); ga.inputs[1].default_value = .8; t.links.new(c.outputs[0], ga.inputs[0]); t.links.new(ga.outputs[0], mu.inputs[7]); mx = t.nodes.new('ShaderNodeVectorMath'); mx.operation = 'SCALE'; mx.inputs['Scale'].default_value = 1.7; t.links.new(mu.outputs[2], mx.inputs[0]); t.links.new(mx.outputs[0], b.inputs['Base Color']); t.links.new(c.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .48; b.inputs['Specular IOR Level'].default_value = .30; M['hair'] = m; return M
def put(name, V, F, mat, uv=None, cols=None, phys=None, sub=0, thick=0.):
    m = bpy.data.meshes.new(name); m.from_pydata(V.tolist(), [], F); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); m.materials.append(mat)
    for k, a in (('col', cols), ('phys', phys)):
        if a is not None: q = m.attributes.new(k, 'FLOAT_COLOR', 'POINT'); q.data.foreach_set('color', np.c_[a, np.ones(len(a))].ravel())
    if uv is not None: li = np.empty(len(m.loops), int); m.loops.foreach_get('vertex_index', li); m.uv_layers.new(name='uv').data.foreach_set('uv', uv[li].ravel())
    if thick: q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = thick; q.offset = -1
    if sub: q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = sub
    return o
STAND = {'curl': (1.15, .35), 0: [('z', .10)], 1: [('x', .02)], 2: [('z', -.05)], 3: [('z', -.06), ('x', -.02)], 4: [('z', .06)], 5: [('z', .10), ('x', .02)]}
def build(n):
    import pickle; B = Body(n); K = Kit(B); o = LOOKS[n]; on, *_ = dress(B, K, o); head(B, K, o, on); arms(B, K, o); J = B.J; a = dict(STAND)
    for up, el, s in ((7, 8, 1), (11, 12, -1)): d = J[el] - J[up]; have = math.atan2(abs(d[0]), -d[2]); a[up] = [('y', s * (have - .20))] + ([('x', -.16)] if s > 0 else [('x', .06)]); a[el] = [('x', -.55 if s > 0 else -.22)] + ([('z', -.12)] if s > 0 else [('z', .10)])
    a[14] = [('y', -.05)]; a[18] = [('y', .05), ('x', -.06)]; a[19] = [('x', .08)]; out = []
    P, G, T = pose(B, B.P, B.W, a); hand = G[9] @ (np.array([J[9][0], J[9][1], J[9][2]]) - J[9]) + T[9]; fing = P[(B.W[:, 24] > .5)]; grip = (fing.mean(0) + hand) / 2 if len(fing) else hand + [0, -.02, -.08]; L, r, q = bow(grip, (.10, -.05, 1), (0, -1, 0)); K2 = Kit(B); wrap = (q > .02) & (q < .10); col = np.where(((q * 60) % 1 < .5)[:, None], GOLD, srgb(0xd08a2a)); K2.tube(L, r, GOLD, seg=14, met=1., rgh=.22, w=0); K2.tube(L[(q < .075)], .0165, srgb(o['wrap']), seg=14, rgh=.7, w=0); K2.tube([L[0], L[-1]], .0014, srgb(0xf4ecd0), seg=5, rgh=.6, w=0)
    for s in (-1, 1):
        for h in (.11, .30, .52, .78): p = L[np.argmin(np.abs(np.linspace(-1, 1, 170) - s * h))]; K2.ball(p, .0205 if h < .6 else .015, PALE, (1, 1, .45), 16, met=1., rgh=.2, w=0)
        K2.ball(L[0 if s < 0 else -1], .011, RUBY, rgh=.06, w=0, mat='gem')
    for p in K.parts: V, *_ = pose(B, p['V'], p['W'], a); out.append({**p, 'V': V, 'W': None})
    for p in K2.parts: out.append({**p, 'W': None})
    pickle.dump(dict(n=n, skin=P, U=B.U, I=B.I, eye=B.eye, parts=out, head=G[5] @ (B.hc - J[5]) + T[5], J=J), open(f'{WORK}/hero{n}.pkl', 'wb')); print('BUILT', n, len(K.parts), sum(len(p['F']) for p in out), 'faces')
VIEW = {'full': (.42, 4.9, .93, 2.02), 'bust': (.38, 1.75, 1.50, .78), 'face': (.30, 1.15, None, .42), 'back': (2.75, 4.9, .93, 2.02)}
def shoot(n, view, out, w=460, spp=20):
    import pickle; d = pickle.load(open(f'{WORK}/hero{n}.pkl', 'rb')); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; M = materials(n); e = d['eye'][d['I']].all(1); put('skin', d['skin'], d['I'][~e].tolist(), M['skin'], d['U'], sub=1); put('eyes', d['skin'], d['I'][e].tolist(), M['eye'], d['U']); G = {}
    for p in d['parts']: G.setdefault((p['mat'], p['thick']), []).append(p)
    for (mat, th), L in G.items():
        F = []; k = 0
        for p in L: F += [tuple(i + k for i in f) for f in p['F']]; k += len(p['V'])
        put(mat, np.concatenate([p['V'] for p in L]), F, M[mat], np.concatenate([p['uv'] if p['uv'] is not None else np.zeros((len(p['V']), 2)) for p in L]), np.concatenate([p['col'] for p in L]), np.concatenate([np.c_[p['met'], p['rgh'], p['met'] * 0] for p in L]), thick=th)
    g = np.linspace(0, 1, 20); m, t, b = nodes('ground'); b.inputs['Base Color'].default_value = (.20, .165, .135, 1); b.inputs['Roughness'].default_value = .9; ang, dist, h, tall = VIEW[view]; ca, sa = math.cos(-ang), math.sin(-ang)
    prof = [(-6, 0), (2.2, 0), (3.0, .12), (3.6, .6), (3.9, 1.6), (4.0, 6)]; X = [(x, y, z) for y, z in prof for x in (-9, 9)]; rot = lambda p: (p[0] * math.cos(ang) + p[1] * math.sin(ang), -p[0] * math.sin(ang) + p[1] * math.cos(ang), p[2]); put('ground', np.array([rot(p) for p in X]), [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(5)], m, sub=2)
    W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; bg = W.node_tree.nodes['Background']; bg.inputs[0].default_value = (.62, .60, .60, 1); bg.inputs[1].default_value = .55; T = Vector((0, -.02, h if h else d['head'][2] - .02)); T = Vector((d['head'][0] * .6, d['head'][1] * .5, T[2])) if view in ('bust', 'face') else T
    for p, en, sz, c in (((-1.9, -2.6, 3.1), 150, 1.3, (1, .90, .76)), ((2.6, -2.0, 1.7), 45, 2.0, (.80, .88, 1)), ((1.4, 2.0, 2.9), 130, .8, (1, .86, .66)), ((-1.9, 1.6, 2.2), 60, .8, (.8, .88, 1))):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = en; l.size = sz; l.color = c; q = bpy.data.objects.new('l', l); q.location = rot(p); q.rotation_euler = (Vector((0, 0, 1.2)) - q.location).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(q)
    cam = bpy.data.cameras.new('c'); ow = w; oh = int(w * 1.62) if view in ('full', 'back') else int(w * 1.2); cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24; cam.lens = 24 * dist / tall; q = bpy.data.objects.new('c', cam); q.location = T + Vector((-math.sin(ang) * dist, -math.cos(ang) * dist, .06 * dist)); q.rotation_euler = (T - q.location).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(q); S.camera = q
    S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = spp; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.transparent_max_bounces = 16; S.cycles.caustics_reflective = S.cycles.caustics_refractive = False; S.render.resolution_x, S.render.resolution_y = ow, oh; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .35; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 93; S.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True); print('SHOT', n, view)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; n = int(a[0]); build(n) if a[1] == 'build' else shoot(n, a[1], a[2], *(int(x) for x in a[3:5]))
