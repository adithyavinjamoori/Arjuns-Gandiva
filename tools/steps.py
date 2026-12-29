"""Workshop script, not part of the game. Turns motion-captured walking and running (CMU Graphics Lab, BVH files)
into short loops for the 22 bones in js/people.js.   python tools/steps.py FOLDER_WITH_BVH"""
import sys, json, base64, struct, os
import numpy as np
SRC = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); N = 32
PAR = [-1,0,1,2,3,4,3,6,7,8,3,10,11,12,0,14,15,16,0,18,19,20]
b = base64.b64decode(json.load(open(HERE + '/../assets/men/men.json'))['men']); n = struct.unpack('<I', b[:4])[0]
J = np.array(json.loads(b[4:4+n])['arjuna']['J'])
def rx(a, ax):
    c, s = np.cos(a), np.sin(a); m = np.zeros(a.shape + (3, 3)); i, j, k = {'X': (0,1,2), 'Y': (1,2,0), 'Z': (2,0,1)}[ax]
    m[..., i, i] = 1; m[..., j, j] = c; m[..., k, k] = c; m[..., j, k] = -s; m[..., k, j] = s; return m
def bvh(path):
    names, par, off, ch, st = [], [], [], [], []; L = open(path).read().split('\n'); i = 0; end = False
    while 'MOTION' not in L[i]:
        w = L[i].split(); i += 1
        if not w: continue
        if w[0] in ('ROOT', 'JOINT'): names.append(w[1]); par.append(st[-1] if st else -1); off.append(None); ch.append(None); cur = len(names) - 1
        elif w[0] == 'End': end = True
        elif w[0] == '{': st.append(-9 if end else cur)
        elif w[0] == '}':
            if st.pop() == -9: end = False
        elif w[0] == 'OFFSET' and not end: off[st[-1]] = [float(x) for x in w[1:]]
        elif w[0] == 'CHANNELS': ch[st[-1]] = w[2:]
    ft = float(L[i+2].split()[2]); D = np.array([[float(x) for x in l.split()] for l in L[i+3:] if l.strip()])
    G, P, k = {}, {}, 0
    for a, nm in enumerate(names):
        R = np.broadcast_to(np.eye(3), (len(D), 3, 3)); T = np.broadcast_to(np.array(off[a]), (len(D), 3)).copy()
        for c in ch[a]:
            if c.endswith('position'): T[:, 'XYZ'.index(c[0])] = D[:, k]
            else: R = R @ rx(np.radians(D[:, k]), c[0])
            k += 1
        if par[a] < 0: G[nm], P[nm] = R, T
        else: p = names[par[a]]; G[nm] = G[p] @ R; P[nm] = P[p] + np.einsum('tij,j->ti', G[p], np.array(off[a]))
    return G, P, ft, dict(zip(names, off))
def swing(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); K = np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3) + K + K @ K / (1 + a @ b)
def quat(m):
    q = np.zeros(m.shape[:-2] + (4,)); t = np.einsum('...ii', m); c = [t, m[...,0,0], m[...,1,1], m[...,2,2]]; k = np.argmax(np.stack(c, -1), -1)
    for ix in np.ndindex(k.shape):
        M, z = m[ix], k[ix]
        if z == 0: s = 2*np.sqrt(1+t[ix]); q[ix] = [(M[2,1]-M[1,2])/s, (M[0,2]-M[2,0])/s, (M[1,0]-M[0,1])/s, s/4]
        else:
            i = z-1; j = (i+1)%3; l = (i+2)%3; s = 2*np.sqrt(1+M[i,i]-M[j,j]-M[l,l]); r = [0]*4; r[i] = s/4; r[j] = (M[j,i]+M[i,j])/s; r[l] = (M[l,i]+M[i,l])/s; r[3] = (M[l,j]-M[j,l])/s; q[ix] = r
    return q
def mats(q):
    x, y, z, w = np.moveaxis(q / np.linalg.norm(q, axis=-1, keepdims=True), -1, 0)
    return np.stack([np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], -1), np.stack([2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], -1), np.stack([2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], -1)], -2)
def smoothsign(q):
    for t in range(1, len(q)): q[t] *= np.where((q[t] * q[t-1]).sum(-1, keepdims=True) < 0, -1, 1)
    return q
C = np.diag([-1., 1, -1])
MAP = {0:'Hips', 1:'LowerBack', 2:'Spine', 3:'Spine1', 4:'Neck1', 5:'Head', 6:'LeftShoulder', 7:'LeftArm', 8:'LeftForeArm', 9:'LeftHand', 10:'RightShoulder', 11:'RightArm', 12:'RightForeArm', 13:'RightHand', 14:'LeftUpLeg', 15:'LeftLeg', 16:'LeftFoot', 17:'LeftToeBase', 18:'RightUpLeg', 19:'RightLeg', 20:'RightFoot', 21:'RightToeBase'}
NEXT = {7:('LeftForeArm', 8), 8:('LeftHand', 9), 11:('RightForeArm', 12), 12:('RightHand', 13), 14:('LeftLeg', 15), 15:('LeftFoot', 16), 18:('RightLeg', 19), 19:('RightFoot', 20)}
def fk(L, root):
    G = np.zeros_like(L); P = np.zeros((len(L), 22, 3)); G[:, 0] = L[:, 0]; P[:, 0] = root
    for i in range(1, 22): p = PAR[i]; G[:, i] = G[:, p] @ L[:, i]; P[:, i] = P[:, p] + np.einsum('tij,j->ti', G[:, p], J[i] - J[p])
    return G, P
SOLE = [(16, [0, -J[16][1], .055]), (17, [0, -J[17][1], 0]), (17, [0, -J[17][1], -.07])]
def soles(G, P):
    return np.stack([np.stack([P[:, i + k] + np.einsum('tij,j->ti', G[:, i + k], np.array(o)) for i, o in SOLE], 1) for k in (0, 4)], 1)
def clip(name, flight, sym=.6):
    G, P, ft, off = bvh(f'{SRC}/{name}.bvh'); hip = P['Hips']; T = len(hip); a, z = int(T*.08), int(T*.94)
    d = hip[z] - hip[a]; h = np.arctan2(d[0], d[2]); H = rx(np.array(-h), 'Y')          # walk towards +z, then turn round to the game's -z
    leg = lambda s: np.linalg.norm(off[s+'Leg']) + np.linalg.norm(off[s+'Foot']); sc = (np.linalg.norm(J[15]-J[14]) + np.linalg.norm(J[16]-J[15])) / leg('Left')
    B = C @ H; hp = np.einsum('ij,tj->ti', B, hip) * sc; R = np.zeros((T, 22, 3, 3))
    for i, nm in MAP.items():
        A = np.eye(3)
        if i in NEXT: A = swing(J[NEXT[i][1]] - J[i], C @ np.array(off[NEXT[i][0]]))
        if i in (9, 13): A = swing(J[i] - J[i-1], C @ np.array(off[MAP[i]]))
        R[:, i] = B @ G[nm] @ C.T @ A
    L = R.copy()
    for i in range(1, 22): L[:, i] = np.swapaxes(R[:, PAR[i]], -1, -2) @ R[:, i]
    q = smoothsign(quat(L)); fz = np.stack([-(np.einsum('ij,tj->ti', B, P[s+'Foot'] - hip)[:, 2]) for s in ('Left', 'Right')], 1); sig = fz[:, 0] - fz[:, 1]
    best = None
    for p in range(int(.45/ft), int(1.5/ft)):
        for s in range(2, T - p - 2, 2):
            e = np.abs((q[s] * q[s+p]).sum(-1)); e = (1 - e).sum() * 60 + np.abs(q[s+1]-q[s]-q[s+p+1]+q[s+p]).sum() * 4
            if sig[s:s+p].max() < .6*sig.max() or sig[s:s+p].min() > .6*sig.min(): continue
            if best is None or e < best[0]: best = (e, s, p)
    e, s, p = best; w = np.linspace(0, 1, p+1)[:, None, None]; c = q[s:s+p+1].copy(); g = q[s+p] * np.where((q[s+p]*q[s]).sum(-1, keepdims=True) < 0, -1, 1)
    c = c + (q[s] - g)[None] * (w - .5)          # spreads the tiny mismatch over the loop
    v = -(hp[s+p] - hp[s]) / (p*ft); sway = hp[s:s+p+1] - hp[s] - (hp[s+p]-hp[s]) * w[:, :, 0]; sway[:, 1] = hp[s:s+p+1, 1]; sway[:, 1] -= (sway[-1, 1]-sway[0, 1]) * (w[:, 0, 0] - .5)
    t = np.linspace(0, p, N, endpoint=False); i0 = t.astype(int); f = t - i0; c = c[i0]*(1-f[:, None, None]) + c[i0+1]*f[:, None, None]; sway = sway[i0]*(1-f[:, None]) + sway[i0+1]*f[:, None]; c /= np.linalg.norm(c, axis=-1, keepdims=True)
    # even out left and right with the mirror image half a cycle later, so that no loop limps
    M = list(range(22)); 
    for x in range(6, 10): M[x], M[x+4] = x+4, x
    for x in range(14, 18): M[x], M[x+4] = x+4, x
    m = np.roll(c, N//2, 0)[:, M] * [1, -1, -1, 1]; m *= np.where((m*c).sum(-1, keepdims=True) < 0, -1, 1); c = c*(1-sym/2) + m*sym/2; c /= np.linalg.norm(c, axis=-1, keepdims=True); ms = np.roll(sway, N//2, 0) * [-1, 1, 1]; sway = sway*(1-sym/2) + ms*sym/2; sway[:, 0] -= sway[:, 0].mean(); sway[:, 2] -= sway[:, 2].mean()
    root = np.stack([sway[:, 0], np.full(N, J[0][1]), sway[:, 2] + J[0][2]], 1); Gg, Pp = fk(mats(c), root); so = soles(Gg, Pp); low = so[..., 1].min((1, 2))
    if flight:          # running: keep the captured rise and fall of the hips, touch the ground at the lowest point
        y = sway[:, 1] - sway[:, 1].mean(); add = -np.percentile(low + y, 12); dy = np.maximum(y + add, -low)
    else: dy = -low
    F = np.abs(np.fft.rfft(dy)); fr = np.fft.rfft(dy); fr[6:] = 0; dy = np.fft.irfft(fr, N); root[:, 1] += dy
    Gg, Pp = fk(mats(c), root); so = soles(Gg, Pp)
    lead = Pp[:, 20, 2] - Pp[:, 16, 2]; k = int(np.argmax(lead)); c = np.roll(c, -k, 0); root = np.roll(root, -k, 0); so = np.roll(so, -k, 0)   # phase 0: left foot furthest ahead
    y = so[..., 1].min(2); down = [so[(np.arange(N))[y[:, f] < .035], f, :, 2].mean(1) for f in (0, 1)]
    vz = []; 
    for f in (0, 1):
        z = so[:, f, 1, 2]; on = (y[:, f] < .03) & (np.roll(y[:, f], -1) < .03); vz.append((np.roll(z, -1) - z)[on].mean() * N)
    stride = float(np.mean(vz)); print(f'{name}: loop {p*ft:.2f}s speed {np.hypot(v[0], v[2]):.2f} m/s captured stride {np.hypot(v[0], v[2])*p*ft:.2f} m, stride by planted foot {stride:.2f} m, seam {e:.2f}, sole low {y.min():.3f}, flight max {y.min(1).max():.3f}, planted {[(y[:,f]<.03).mean().round(2) for f in (0,1)]}')
    return dict(t=round(p*ft, 3), stride=round(stride, 3), q=c, r=root - J[0])
if __name__ == '__main__':
    pick = {'walk': ('35_01', 0), 'jog': ('35_17', 1), 'run': ('09_05', 1)}
    if len(sys.argv) > 2:
        for f in sorted(os.listdir(SRC)):
            if f.endswith('.bvh'): clip(f[:-4], f[:2] in ('09',) or f in ('02_03.bvh', '16_35.bvh', '35_17.bvh'))
        sys.exit()
    out = {}
    for k, (f, fl) in pick.items(): c = clip(f, fl); out[k] = dict(t=c['t'], stride=c['stride'], q=base64.b64encode((smoothsign(c['q'])*32767).round().astype('<i2').tobytes()).decode(), r=[[round(float(x), 4) for x in v] for v in c['r']])
    json.dump(out, open(HERE + '/../assets/men/steps.json', 'w'), separators=(',', ':'))
