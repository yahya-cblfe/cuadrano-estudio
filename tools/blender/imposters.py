"""Cuadrano Estudio · render billboard ('impostor') textures for the web walkthroughs (own renders of CC0 / own models).
  blender -b --factory-startup -P tools/blender/imposters.py
Writes media-src/trees_g/cypress_side.png (512x1024) and lavender_row.png (1024x256), RGBA, soft even light so they
sit well under the web scenes' own sun + sky. Olive / umbrella-pine impostors come from CC0 Poly Haven trees
(island_tree_02, jacaranda_tree) rendered the same way (media-src/trees_g/olive_side.png, jacaranda_side.png)."""
import bpy, bmesh, math, os, random, sys, glob
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = ROOT + '/media-src/trees_g'
PHB = ROOT + '/media-src/phb'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 96; sc.cycles.use_denoising = True
sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Strength'].default_value = .9
w.node_tree.nodes['Background'].inputs['Color'].default_value = (.85, .9, 1, 1)
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 2.2; sun.rotation_euler = (math.radians(50), 0, math.radians(20))


def lin(h): return tuple(((h >> s & 255) / 255) ** 2.2 for s in (16, 8, 0))


def leafy(m, c1, c2, scale=26, bump=.9):
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); tc = nt.nodes.new('ShaderNodeTexCoord')
    n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = scale; n1.inputs['Detail'].default_value = 8
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = scale * 2.4
    nt.links.new(tc.outputs['Object'], n1.inputs['Vector']); nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*lin(c1), 1); cr.color_ramp.elements[1].color = (*lin(c2), 1)
    cr.color_ramp.elements[0].position = .3; cr.color_ramp.elements[1].position = .72
    nt.links.new(n1.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'; nt.links.new(n1.outputs['Fac'], mx.inputs[0]); nt.links.new(vo.outputs['Distance'], mx.inputs[1])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; nt.links.new(mx.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = .8


def ortho(cx, cz, w, h, res):
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(w, h); cam.location = (cx, -40, cz); cam.rotation_euler = (math.radians(90), 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = res
    return cam


def clear():
    for o in list(sc.collection.objects):
        if o.type != 'LIGHT': bpy.data.objects.remove(o)


# ---- cypress: displaced spindle (same as the Cycles pass), 1 x 8 m -> 512 x 1024 (image spans 4 x 8 m)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=36, radius=1.0)
for v in bm.verts:
    z = (v.co.z + 1) / 2; prof = (math.sin(math.pi * min(1, z * 1.08)) ** .55) * (1 - .55 * z)
    v.co.x *= .78 * prof + .04; v.co.y *= .78 * prof + .04; v.co.z = .35 + z * 7.6
me = bpy.data.meshes.new('Cyp'); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
m = bpy.data.materials.new('CypLeaf'); m.use_nodes = True; leafy(m, 0x111b0b, 0x34492a, scale=34, bump=1.2); me.materials.append(m)
o = bpy.data.objects.new('Cyp', me); sc.collection.objects.link(o)
t = bpy.data.textures.new('n', 'CLOUDS'); t.noise_scale = .32; t.noise_depth = 2
s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 2
d = o.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = .42; d.texture_coords = 'GLOBAL'
tr = bpy.data.objects.new('Trunk', bpy.data.meshes.new('T')); sc.collection.objects.link(tr)
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=.1, radius2=.07, depth=1.0); bmesh.ops.translate(bm, vec=(0, 0, .5), verts=bm.verts); bm.to_mesh(tr.data); bm.free()
bk = bpy.data.materials.new('Bark'); bk.use_nodes = True; next(n for n in bk.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*lin(0x4a3d30), 1); tr.data.materials.append(bk)
ortho(0, 4.0, 4.0, 8.0, (512, 1024))
sc.render.filepath = OUT + '/cypress_side.png'; bpy.ops.render.render(write_still=True); print('IMP cypress')
clear()

# ---- lavender / low shrub row: scanned CC0 wild rooibos bushes in a 4 x 1 m strip -> 1024 x 256
f = glob.glob(f'{PHB}/wild_rooibos_bush/*.blend')[0]
with bpy.data.libraries.load(f, link=False) as (s_, d_):
    d_.objects = [n for n in s_.objects if n.endswith('_LOD1')]
src = [o for o in d_.objects if o is not None]
for o in src: o.location = (0, 0, -50); sc.collection.objects.link(o)
rnd = random.Random(4); x = -1.85
while x < 1.9:
    c = rnd.choice(src).copy(); c.location = (x, rnd.uniform(-.1, .1), 0); c.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
    k = rnd.uniform(1.5, 1.9); c.scale = (k, k, k); sc.collection.objects.link(c); x += rnd.uniform(.26, .36)
# tint toward lavender grey-green with lilac tips
for mat in bpy.data.materials:
    if not mat.node_tree: continue
    b = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b and b.inputs['Base Color'].links:
        nt = mat.node_tree; src_sock = b.inputs['Base Color'].links[0].from_socket
        hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Hue'].default_value = .56; hs.inputs['Saturation'].default_value = .7; hs.inputs['Value'].default_value = .8
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .75
        nt.links.new(src_sock, hs.inputs['Color']); nt.links.new(hs.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (.55, .75, .5, 1)
        nt.links.new(mx.outputs[2], b.inputs['Base Color'])
ortho(0, .5, 4.0, 1.0, (1024, 256))
sc.render.filepath = OUT + '/lavender_row.png'; bpy.ops.render.render(write_still=True); print('IMP lavender')
