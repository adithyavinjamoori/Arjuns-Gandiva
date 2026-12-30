"""Workshop script, not part of the game: paints the strokes of a face (from bake.mjs --face=n) on the picture of the skin.
python tools/skin.py <ink.json> <out.webp> [<relief.webp>]"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
INK = {'blood': (150, 62, 44), 'hair': (24, 15, 11), 'stub': (40, 28, 23), 'shade': (70, 36, 22), 'light': (205, 158, 118), 'lip': (128, 78, 58), 'scar': (176, 118, 92), 'scarline': (214, 160, 132), 'red': (150, 24, 16)}
d = json.load(open(sys.argv[1])); src = Image.open('tools/skin-hero-plain.webp').convert('RGB'); W, H = src.size
box = (1390, 560, 2048, 1488); K = 4; w, h = (box[2] - box[0]) * K, (box[3] - box[1]) * K
px = lambda u, v: ((u * W - box[0]) * K, ((1 - v) * H - box[1]) * K)
out = np.asarray(src.crop(box)).astype(float)
def lay(mask, ink):
    global out; a = np.asarray(mask.resize((w // K, h // K), Image.LANCZOS)).astype(float)[..., None] / 255; out = out * (1 - a) + np.array(INK[ink]) * a
for ink, r in sorted({(q[0], q[1]) for q in d['D']}):   # soft shadows and lights first
    k = 2; m = np.zeros((h // K, w // K)); yy, xx = np.mgrid[0:h // K, 0:w // K]
    for i, R, a, (u, v) in d['D']:
        if (i, R) == (ink, r): x, y = px(u, v); m = 1 - (1 - m) * (1 - a * np.exp(-(((xx - x / K) ** 2 + (yy - y / K) ** 2) / (R * R * .7))))
    out = out * (1 - m[..., None]) + np.array(INK[ink]) * m[..., None]
for ink in ['lip', 'stub', 'scar', 'scarline', 'red', 'hair']:
    L = [q for q in d['S'] if q[0] == ink]
    if not L: continue
    for lo, hi in ((0, .45), (.45, .7), (.7, 2)):
        m = Image.new('L', (w, h)); g = ImageDraw.Draw(m)
        for _, wd, a, p in L:
            if lo <= a < hi: g.line([px(p[i], p[i + 1]) for i in range(0, len(p), 2)], fill=int(min(1, a) * 255), width=max(1, round(wd * K)), joint='curve')
        lay(m.filter(ImageFilter.GaussianBlur(1.4 if ink in ('hair', 'stub') else 5)), ink)
full = src.copy(); full.paste(Image.fromarray(out.clip(0, 255).astype('uint8')), box[:2]); m = Image.new('L', src.size); g = ImageDraw.Draw(m)   # eyes: dark brown instead of red
for t in d['E']: g.polygon([(t[i] * W, (1 - t[i + 1]) * H) for i in (0, 2, 4)], fill=255)
a = np.asarray(full).astype(float); q = np.asarray(m).astype(float)[..., None] / 255; grey = a.mean(2, keepdims=True); eye = (grey + (a - grey) * .45) * np.where(grey < 95, .72, 1.06)
if d.get('I'):   # a brown iris that can be told from the pupil, whites a little less bright
    t = np.clip((grey - 14) / 40, 0, 1) * np.clip((120 - grey) / 45, 0, 1); eye = eye * (1 - t * .8) + np.array([98, 58, 32]) * (grey / 62) ** .8 * t * .8; eye = np.where(grey > 120, eye * .90, eye)
a = a * (1 - q) + eye * q
rng = np.random.default_rng(4)
def noise(size, blur): return np.asarray(Image.fromarray(rng.random((size, size)).astype('float32')).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(blur))) if blur else np.asarray(Image.fromarray(rng.random((size, size)).astype('float32')).resize((W, H), Image.BICUBIC))
wide = (noise(48, 0) - .5) * .5 + (noise(160, 0) - .5) * .5   # skin is never one even colour
a = a * (1 + (1 - q) * wide[..., None] * np.array([.10, .15, .17])); L = d.get('R') or []; rel = np.zeros((H, W), 'float32')
for dep, wd, p in L:   # furrows and ridges, soft at both ends
    m = Image.new('L', (W // 2, H // 2)); g = ImageDraw.Draw(m); n = len(p) // 2
    for i in range(n - 1):
        k = min(1, min(i + 1, n - 1 - i) / (n * .22)); g.line([(p[i * 2] * W / 2, (1 - p[i * 2 + 1]) * H / 2), (p[i * 2 + 2] * W / 2, (1 - p[i * 2 + 3]) * H / 2)], fill=int(255 * k), width=max(1, round(wd * .55)))
    bx = m.getbbox()
    if not bx: continue
    pad = int(wd * 2) + 3; bx = (max(0, bx[0] - pad), max(0, bx[1] - pad), min(W // 2, bx[2] + pad), min(H // 2, bx[3] + pad)); c = m.crop(bx).filter(ImageFilter.GaussianBlur(wd * .5)); c = c.resize((c.width * 2, c.height * 2), Image.BICUBIC); v = np.asarray(c).astype('float32') / 255; v = v / max(.35, v.max()); y0, x0 = bx[1] * 2, bx[0] * 2; r = rel[y0:y0 + v.shape[0], x0:x0 + v.shape[1]]; v = v[:r.shape[0], :r.shape[1]]; r += v * dep * wd * .42
dark = np.clip(-rel / 4.5, 0, 1)[..., None]; a = a * (1 - dark * np.array([.20, .26, .30]) * (1 - q))
Image.fromarray(a.clip(0, 255).astype('uint8')).save(sys.argv[2], quality=93)
if len(sys.argv) > 3:   # the relief: pores, fine creases, muscles, veins
    pores = -np.clip(noise(900, 0) - .62, 0, 1) * 2.6 + (noise(420, 0) - .5) * .18 + (noise(1400, 0) - .5) * .5; h = rel + pores * .5
    dx = np.roll(h, -1, 1) - np.roll(h, 1, 1); dy = np.roll(h, -1, 0) - np.roll(h, 1, 0); n = np.dstack([-dx * .5, dy * .5, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); Image.fromarray(((n * .5 + .5) * 255).round().astype('uint8')).save(sys.argv[3], quality=72, method=4) 