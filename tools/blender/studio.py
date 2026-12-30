"""Workshop script, not part of the game: puts a person from the game into Blender, in soft daylight, and takes pictures.
blender -b --factory-startup -P tools/blender/studio.py -- .blender/arjuna.json .blender/before"""
import bpy, json, sys, math, os
from mathutils import Vector
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def mesh(name, q):
    n = len(q['p']) // 3
    m = bpy.data.meshes.new(name)
    P, I = q['p'], q['i']
    m.from_pydata([P[k:k + 3] for k in range(0, n * 3, 3)], [], [I[k:k + 3] for k in range(0, len(I), 3)])
    uv = m.uv_layers.new(name='uv'); loops = [0] * len(m.loops); m.loops.foreach_get('vertex_index', loops)
    flat = [0.0] * (len(loops) * 2)
    for k, v in enumerate(loops): flat[k * 2] = q['u'][v * 2]; flat[k * 2 + 1] = q['u'][v * 2 + 1]
    uv.data.foreach_set('uv', flat)
    col = m.attributes.new('c', 'FLOAT_COLOR', 'POINT'); col.data.foreach_set('color', q['c'])
    m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))
    o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o

def picture(path, data=False):
    im = bpy.data.images.load(os.path.join(ROOT, path), check_existing=True)
    if data: im.colorspace_settings.name = 'Non-Color'
    return im

class Mat:
    """A material with a handle on its nodes."""
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = next(n for n in s.t.nodes if n.type == 'BSDF_PRINCIPLED')
    def node(s, kind, **kw):
        n = s.t.nodes.new(kind)
        for k, v in kw.items(): setattr(n, k, v)
        return n
    def link(s, a, b): s.t.links.new(a, b)

def skin(color='assets/men/skin-hero.webp', relief='assets/men/skin-hero-n.webp'):
    s = Mat('skin'); c = s.node('ShaderNodeTexImage', image=picture(color)); n = s.node('ShaderNodeTexImage', image=picture(relief, True)); nm = s.node('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = .8
    s.link(c.outputs['Color'], s.b.inputs['Base Color']); s.link(n.outputs['Color'], nm.inputs['Color']); s.link(nm.outputs['Normal'], s.b.inputs['Normal'])
    s.b.inputs['Roughness'].default_value = .5; s.b.inputs['Subsurface Weight'].default_value = .12; s.b.inputs['Subsurface Radius'].default_value = (.012, .005, .003); return s.m

def cloth():
    s = Mat('cloth'); a = s.node('ShaderNodeAttribute', attribute_name='c'); g = s.node('ShaderNodeGamma'); g.inputs['Gamma'].default_value = 2; s.link(a.outputs['Color'], g.inputs['Color']); s.link(g.outputs['Color'], s.b.inputs['Base Color']); s.b.inputs['Roughness'].default_value = .75; return s.m

def oldhair():
    s = Mat('oldhair'); s.b.inputs['Base Color'].default_value = (.012, .010, .010, 1); s.b.inputs['Roughness'].default_value = .45; return s.m

def studio(size=(560, 640), samples=16):
    S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = samples; S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.cycles.transparent_max_bounces = 24; S.render.resolution_x, S.render.resolution_y = size; S.view_settings.view_transform = 'AgX'; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 92
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.42, .50, .62, 1); bg.inputs[1].default_value = .75
    for p, e, sz, c in (((-1.6, -2.2, 3.0), 95, 1.2, (1, .93, .82)), ((2.2, -1.0, 2.0), 22, 1.6, (.75, .86, 1)), ((.8, 2.0, 2.8), 60, .9, (1, .95, .88))):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = sz; l.color = c; o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = (Vector((0, 0, 1.6)) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o)
    cam = bpy.data.cameras.new('cam'); cam.lens = 85; c = bpy.data.objects.new('cam', cam); S.collection.objects.link(c); S.camera = c; return c

def shoot(cam, out, head, views=((.45, 1.35), (0, 1.35), (-1.35, 1.35))):
    T = Vector((0, head[2] - .02, head[1] + .055))
    for k, (a, d) in enumerate(views):
        cam.location = T + Vector((-math.sin(a) * d, -math.cos(a) * d, .03)); cam.rotation_euler = (T - cam.location).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.render.filepath = os.path.abspath(f'{out}-{k}.jpg'); bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; bpy.ops.wm.read_factory_settings(use_empty=True); d = json.load(open(src)); mats = {'skin': skin(), 'gear': cloth(), 'hair': oldhair()}
    for k, q in d['parts'].items(): o = mesh(k, q); o.data.materials.append(mats[k])
    shoot(studio(), out, d['J'][5]); print('PICTURES DONE')
