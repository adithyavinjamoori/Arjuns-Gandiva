// The speed panel: how many pictures a second, what each one costs, and how the picture quality is set.
const el = document.createElement('pre'); el.id = 'stats'; el.hidden = true; el.setAttribute('aria-label', 'Speed'); document.body.append(el);
let name = '', at = 0, L = [], work = 0;
/** What the graphics chip calls itself. */
export function chip(gl) { if (name) return name; const X = gl.getExtension('WEBGL_debug_renderer_info'); name = String(X ? gl.getParameter(X.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER)); return name; }
/** Chips built into the processor share its memory and need a lighter picture. */
export const builtIn = s => /intel|iris|uhd|hd graphics|radeon\(tm\) (\w+ )?graphics|radeon graphics|vega \d+ |swiftshader|llvmpipe|basic render/i.test(s) && !/arc\(tm\) [ab]\d|arc [ab]\d/i.test(s);
export const showStats = v => { el.hidden = !v; L = []; at = 0; };
/** Once a frame. ms: since the last picture, cpu: the processor's share of it. */
export function count(ms, cpu, now, r, preset) {
  if (el.hidden) return; if (ms < 1000) { L.push(ms); work += cpu; } if (now - at < 500 || L.length < 2) return; const n = L.length, avg = L.reduce((a, b) => a + b, 0) / n, worst = Math.max(...L), i = r.info, c = r.domElement, short = name.replace(/^ANGLE \((.*)\)$/, '$1').split(',').slice(0, 2).pop().replace(/\(R\)|\(TM\)|\(0x\w+\)|Direct3D.*$/gi, '').trim();
  el.textContent = `${Math.round(1000 / avg)} FPS   ${avg.toFixed(1)} ms   worst ${worst.toFixed(0)} ms\nprocessor ${(work / n).toFixed(1)} ms\ndraw calls ${i.render.calls}   triangles ${Math.round(i.render.triangles / 1000)}k\nshapes ${i.memory.geometries}   pictures ${i.memory.textures}\n${preset}, drawn at ${c.width} x ${c.height}\n${short}`; L = []; work = 0; at = now;
}
