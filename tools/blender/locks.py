"""Workshop script, not part of the game: grows real strands of hair in Blender and takes their picture, eight locks side by side, then a full mat for the scalp and the plait.
blender -b --factory-startup -P tools/blender/locks.py -- .blender/locks.png"""
import bpy, sys, os, math, random
out = os.path.abspath(sys.argv[sys.argv.index('--') + 1]); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; R = random.Random(7)
# each lock: strands, width at the root and the tip, wave, how uneven the ends are, stray hairs
LOCKS = [(330, .44, .20, .008, .18, 6), (300, .44, .14, .016, .26, 8), (270, .43, .24, .014, .32, 10), (240, .42, .10, .024, .30, 9), (170, .41, .16, .022, .44, 12), (110, .40, .24, .030, .55, 12), (48, .38, .30, .040, .65, 10), (20, .34, .34, .050, .70, 6), (900, .98, .98, .010, 0, 0)]
m = bpy.data.materials.new('hair'); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = .38; b.inputs['Specular IOR Level'].default_value = .6
info = t.nodes.new('ShaderNodeObjectInfo'); at = t.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'tone'; t.links.new(at.outputs['Color'], b.inputs['Base Color'])
for k, (n, w0, w1, wave, uneven, stray) in enumerate(LOCKS):
    P, F, C = [], [], []; x0 = k + .5 if k < 8 else 9.0; full = k == 8; clumps = [(R.uniform(-1, 1), R.uniform(0, 6.28), R.uniform(.6, 1.4)) for _ in range(max(3, n // 16))]
    for i in range(n + stray):
        free = i >= n; u = R.uniform(-1, 1); c = min(clumps, key=lambda q: abs(q[0] - u)); L = 1 - uneven * R.random() ** 1.7; z = R.uniform(-.06, .06); ph = R.uniform(0, 6.28); tone = R.uniform(.16, .62) ** 1.1; r0 = R.uniform(.0058, .0098); start = 0 if full else R.random() ** 2 * .035; prev = None
        for j in range(25):
            s = j / 24; y = 1 - start - s * (L - start); pull = 0 if full else s ** 1.2 * .72; xx = (u * (1 - pull) + c[0] * pull * .92) * ((w0 * (1 - s) + w1 * s)) + wave * math.sin(s * 6.5 * c[2] + c[1]) * s + .006 * math.sin(s * 17 + ph) * s
            if free: xx += (.10 * math.sin(s * 3 + ph) + .05 * math.sin(s * 9 + ph)) * s ** 1.3
            xx = max(-.98, min(.98, xx)) if full else max(-.47, min(.47, xx)); r = r0 * (1 if full else 1 - .7 * s ** 2.4); zz = z + .05 * math.sin(s * 5 + c[1]); o = len(P)
            for a in range(3): q = a * 2.094; P.append(((x0 + xx) / 2 + math.cos(q) * r / 2, zz + math.sin(q) * r, y * 4)); C.append(tone * (.80 + .35 * s))
            if prev is not None:
                for a in range(3): F.append((prev + a, prev + (a + 1) % 3, o + (a + 1) % 3, o + a))
            prev = o
    me = bpy.data.meshes.new(f'l{k}'); me.from_pydata(P, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); a = me.attributes.new('tone', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [v for c in C for v in (c, c, c, 1)]); me.materials.append(m); o = bpy.data.objects.new(f'l{k}', me); S.collection.objects.link(o)
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 5; c = bpy.data.objects.new('c', cam); c.location = (2.5, -5, 2); c.rotation_euler = (math.pi / 2, 0, 0); S.collection.objects.link(c); S.camera = c
for loc, e, sz in (((0, -4, 6), 260, 3), ((5, -4, 3), 120, 3)):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = sz; q = bpy.data.objects.new('l', l); q.location = loc; from mathutils import Vector; q.rotation_euler = (Vector((2, 0, 2)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(q)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = .5; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = 14; S.cycles.use_denoising = False; S.cycles.max_bounces = 2; S.render.film_transparent = True; S.render.resolution_x = 1280; S.render.resolution_y = 1024; S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.filepath = out; bpy.ops.render.render(write_still=True); print('LOCKS DONE')
