"""Cuadrano Estudio · generic 3D walkthrough concepts (own work). No real place, plan, photo or brand is used.
  blender -b --factory-startup -P tools/blender/scenes.py -- masia|habitacion|villa
Writes media-src/glb/<scene>.raw.glb + <scene>.json (walk areas, blockers, viewpoints; three.js coordinates).
Then tools/compress.sh -> site assets (meshopt + WebP)."""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

WHICH = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'masia'


# ------------------------------------------------------------------ shared vegetation & landscape (own procedural)
def V(x, y, z): return Vector((x, y, z))


IMP = ROOT + '/media-src/trees_g'   # billboard textures: renders of CC0 Poly Haven trees + our own cypress/shrub renders


def imp_mat(img):
    """Alpha-clipped (glTF MASK) foliage card material."""
    key = 'Imp_' + img
    if key in G_M: return G_M[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{IMP}/{img}.png', check_existing=True)
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    r = nt.nodes.new('ShaderNodeMath'); r.operation = 'ROUND'
    nt.links.new(t.outputs['Alpha'], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = .9
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    G_M[key] = m
    return m


def billboard(name, img, w, h, quads=3, z0=-.04, rot=0.0, round_n=.65):
    """Crossed vertical cards (base on the ground) with normals bent outward from the crown centre,
    so the flat cards shade like a volume under the sun."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap')
    for k in range(quads):
        a = rot + math.pi * k / quads; c, s_ = math.cos(a) * w / 2, math.sin(a) * w / 2
        vs = [bm.verts.new(p) for p in ((-c, -s_, z0), (c, -s_ if False else s_, z0), (c, s_, z0 + h), (-c, -s_, z0 + h))]
        vs[1].co = Vector((c, s_, z0)); vs[0].co = Vector((-c, -s_, z0)); vs[3].co = Vector((-c, -s_, z0 + h))
        f = bm.faces.new(vs)
        for l, (u, v_) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = (u, v_)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(imp_mat(img))
    ctr = Vector((0, 0, z0 + h * .55))
    ns = []
    for l in me.loops:
        p = me.vertices[l.vertex_index].co; d = (p - ctr); d.z *= .6
        n = d.normalized().lerp(Vector((0, 0, 1)), .25).normalized()
        ns.append(n)
    try: me.normals_split_custom_set(ns)
    except Exception as e: print('custom normals', e)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


G_M = {}
WEB_V2 = True   # billboard trees for the GLB (the Cycles pass in cinema.py swaps these for full 3D scans)


def olive(seed=1, H=4.2):
    if WEB_V2:
        return billboard(f'Olive{seed}', 'olive_side', H * 1.08, H * 1.08, 3, rot=seed)
    rnd = random.Random(seed); bark = tex_mat('Bark', 'weathered_brown_planks', 0x6d655a, .95, normal=False)
    parts = []
    base = V(0, 0, 0); top = V(rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), H * .42)
    parts.append(tube('olive_tr', [base, (base + top) / 2 + V(.15, -.1, 0), top], [.26, .2, .15], bark))
    cl = []
    for i in range(3):
        a = 2 * math.pi * i / 3 + rnd.uniform(-.4, .4)
        tip = top + V(math.cos(a) * 1.1, math.sin(a) * 1.1, H * .3)
        parts.append(tube('olive_br', [top, (top + tip) / 2 + V(0, 0, .2), tip], [.13, .09, .05], bark, seg=6))
        for k in range(4):
            cl.append((tip + V(rnd.uniform(-.7, .7), rnd.uniform(-.7, .7), rnd.uniform(-.1, .7)), rnd.uniform(.75, 1.05), (1, 1, .72)))
    cl.append((top + V(0, 0, H * .45), 1.1, (1.2, 1.2, .7)))
    parts.append(foliage('olive_fo', cl, 0x55613f, 0x9aa577, vcol_mat('Foliage'), seed, amp=.3))
    return join(parts, f'Olive{seed}')


def cypress(seed=3, H=8.0):
    if WEB_V2:
        return billboard(f'Cypress{seed}', 'cypress_side', H * .5, H, 2, rot=seed)
    rnd = random.Random(seed); bark = tex_mat('Bark', 'weathered_brown_planks', 0x6d655a, .95, normal=False)
    cl = []
    n = 6
    for i in range(n):
        t = i / (n - 1); r = .75 * (1 - t * .75) + .12
        cl.append((V(rnd.uniform(-.05, .05), rnd.uniform(-.05, .05), .8 + t * (H - 1.6)), r, (1, 1, 1.7)))
    f = foliage('cyp_fo', cl, 0x22331f, 0x4b5f37, vcol_mat('Foliage'), seed, amp=.18)
    t = tube('cyp_tr', [V(0, 0, 0), V(0, 0, 1.2)], [.16, .12], bark)
    return join([f, t], f'Cypress{seed}')


def pine(seed=5, H=11.0):
    if WEB_V2:
        return billboard(f'Pine{seed}', 'jacaranda_side', H * 1.15, H, 3, rot=seed)
    rnd = random.Random(seed); bark = tex_mat('Bark', 'weathered_brown_planks', 0x6d655a, .95, normal=False)
    top = V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), H * .78)
    parts = [tube('pine_tr', [V(0, 0, 0), V(top.x * .3, top.y * .3, H * .4), top], [.34, .24, .14], bark)]
    cl = [(top + V(0, 0, .5), 2.6, (1.25, 1.25, .45))]
    for i in range(7):
        a = 2 * math.pi * i / 7 + rnd.uniform(-.3, .3)
        cl.append((top + V(math.cos(a) * 2.5, math.sin(a) * 2.5, rnd.uniform(-.2, .4)), rnd.uniform(1.4, 1.9), (1.1, 1.1, .5)))
    parts.append(foliage('pine_fo', cl, 0x2f4428, 0x6c7f48, vcol_mat('Foliage'), seed, amp=.22))
    return join(parts, f'Pine{seed}')


def shrub(seed=7, r=.6, c0=0x3f5633, c1=0x7c8f55, n=3):
    rnd = random.Random(seed)
    cl = [(V(rnd.uniform(-r * .5, r * .5), rnd.uniform(-r * .5, r * .5), r * .7), r * rnd.uniform(.7, 1), (1, 1, .85)) for _ in range(n)]
    return foliage(f'Shrub{seed}', cl, c0, c1, vcol_mat('Foliage'), seed, amp=.22)


def lavender_row(name, x0, x1, y, seed=11, step=.55):
    if WEB_V2 and x1 - x0 > .5:   # strip of shrub cards along the row (4 m texture repeated)
        parts = []; x = x0 - .2
        while x < x1:
            seg = min(4.0, x1 + .2 - x)
            o = billboard(name + '_s', 'lavender_row', 4.0, 1.0, 1, z0=-.02)
            o.scale = (seg / 4.0, 1, .8); o.location = V(x + seg / 2, y, 0); parts.append(o)
            o2 = billboard(name + '_s', 'lavender_row', 4.0, 1.0, 1, z0=-.02, rot=math.pi)
            o2.scale = (seg / 4.0, 1, .8); o2.location = V(x + seg / 2, y + .12, 0); parts.append(o2)
            x += seg
        for q in parts:
            bpy.context.view_layer.objects.active = q; q.select_set(True)
        bpy.ops.object.select_all(action='DESELECT')
        for q in parts: q.select_set(True)
        bpy.context.view_layer.objects.active = parts[0]
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        return join(parts, name)
    rnd = random.Random(seed); cl = []
    x = x0
    while x <= x1:
        cl.append((V(x + rnd.uniform(-.06, .06), y + rnd.uniform(-.06, .06), .26), .3, (1, 1, .8)))
        x += step
    f = foliage(name, cl, 0x58663f, 0x8e82a6, vcol_mat('Foliage'), seed, amp=.3)
    return f


def hills(seed=21, r0=70, r1=150, hmax=16, c0=0x6f7a4a, c1=0xa99a6a, seg=72, rings=5):
    """Low-poly ring of rolling hills around the scene (vertex coloured)."""
    rnd = random.Random(seed); bm = bmesh.new(); col = bm.loops.layers.color.new('Col')
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    grid = []
    for j in range(rings + 1):
        r = r0 + (r1 - r0) * j / rings; row = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            h = 0 if j == 0 else hmax * (.35 + .35 * math.sin(3 * a + ph[0]) * math.sin(2 * a + ph[1]) + .3 * math.sin(7 * a + ph[2])) * min(1, j / 2) * (1 - .3 * (j == rings))
            row.append(bm.verts.new((r * math.cos(a), r * math.sin(a), max(0, h) - .5)))
        grid.append(row)
    a, b = lin(c0), lin(c1)
    for j in range(rings):
        for i in range(seg):
            f = bm.faces.new((grid[j][i], grid[j][(i + 1) % seg], grid[j + 1][(i + 1) % seg], grid[j + 1][i]))
            for l in f.loops:
                k = max(0, min(1, l.vert.co.z / hmax + rnd.uniform(-.1, .1)))
                l[col] = (*[a[q] + (b[q] - a[q]) * k for q in range(3)], 1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        if f.normal.z < 0: f.normal_flip()
    return mesh_obj('Hills', bm, vcol_mat('Land', .95), smooth=True)


def fields(seed=31, x0=-60, x1=60, y0=-70, y1=-18, n=14):
    """Patchwork of field plots (wheat / green / ploughed) beyond the estate, vertex coloured."""
    rnd = random.Random(seed); bm = bmesh.new(); col = bm.loops.layers.color.new('Col')
    pal = [0xc9b27a, 0xb9a46a, 0x8d9a5c, 0x7a8a50, 0x9c7f5e, 0xd2bf88]
    xs = sorted([x0, x1] + [rnd.uniform(x0, x1) for _ in range(4)]); ys = sorted([y0, y1] + [rnd.uniform(y0, y1) for _ in range(3)])
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            c = lin(rnd.choice(pal)); g = .25
            vs = [bm.verts.new((x, y, -.02)) for x, y in ((xs[i] + g, ys[j] + g), (xs[i + 1] - g, ys[j] + g), (xs[i + 1] - g, ys[j + 1] - g), (xs[i] + g, ys[j + 1] - g))]
            f = bm.faces.new(vs)
            for l in f.loops: l[col] = (*c, 1)
    return mesh_obj('Fields', bm, vcol_mat('Land', .95))


def ground(size=320, tex='leafy_grass', uv=4.0, tint=None, hole=None):
    h = size / 2
    if not hole:
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=h)
        return mesh_obj('Ground', bm, tex_mat('Grass', tex, tint, .95), uv, (0, 0, -.03))
    a, b, c, d = hole; bm = bmesh.new()
    for (x0, x1, y0, y1) in ((-h, h, -h, c), (-h, h, d, h), (-h, a, c, d), (b, h, c, d)):
        bm.faces.new([bm.verts.new((x, y, 0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
    return mesh_obj('Ground', bm, tex_mat('Grass', tex, tint, .95), uv, (0, 0, -.03))


def plane(name, x0, x1, y0, y1, z, mat, uv=1.0):
    bm = bmesh.new(); vs = [bm.verts.new((x, y, z)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; bm.faces.new(vs)
    return mesh_obj(name, bm, mat, uv)


def soft(name, size, loc, mat, r=.06, rot=0.0, uv=.5):
    """Cushion / mattress: bevelled box."""
    return box(name, size, loc, mat, uv, rot, bevel=min(r, min(size) * .45))


def festoon(name, a, b, sag, n, bulb_m, cable_m):
    pts = [a.lerp(b, t / 12) - V(0, 0, sag * 4 * (t / 12) * (1 - t / 12)) for t in range(13)]
    objs = [tube(name + '_c', pts, [.008] * len(pts), cable_m, seg=4)]
    for k in range(1, n):
        t = k / n; p = a.lerp(b, t) - V(0, 0, sag * 4 * t * (1 - t))
        objs.append(sphere(name + '_b', .045, p - V(0, 0, .05), bulb_m, sub=1))
    return join(objs, name)


def window(name, x, y, z, w, h, face_y=-1, shutter_m=None, frame_m=None, glass_m=None, arched=False, sill_m=None):
    """Window assembly on a wall whose outer face is at y (normal pointing face_y)."""
    o = []
    d = face_y * .04
    if arched:
        o.append(arch_opening(name + '_g', w, h, .06, V(x, y + d * .2, z), glass_m))
        o.append(arch_opening(name + '_f', w + .22, h + .11, .05, V(x, y + d * .6, z - .05), frame_m))
    else:
        o.append(box(name + '_g', (w, .06, h), V(x, y + d * .2, z), glass_m))
        o.append(box(name + '_l', (w + .36, .14, .16), V(x, y + face_y * .05, z + h), frame_m, .6))
        o.append(box(name + '_s', (w + .26, .2, .07), V(x, y + face_y * .08, z - .07), sill_m or frame_m, .6))
        o.append(box(name + '_jl', (.12, .1, h), V(x - w / 2 - .06, y + face_y * .03, z), frame_m, .6))
        o.append(box(name + '_jr', (.12, .1, h), V(x + w / 2 + .06, y + face_y * .03, z), frame_m, .6))
        if shutter_m:
            for s in (-1, 1):
                sh = box(name + f'_sh{s}', (w / 2, .04, h * .98), V(0, 0, 0), shutter_m, .5)
                sh.data.transform(__import__('mathutils').Matrix.Translation((s * w / 4, 0, 0)))
                sh.location = V(x + s * (w / 2 + .08), y + face_y * .1, z)
                sh.rotation_euler = (0, 0, s * face_y * math.radians(-160))
                o.append(sh)
                # louvre lines
                for k in range(1, 8):
                    sl = box(name + f'_lv{s}{k}', (w / 2 * .9, .015, .018), V(0, 0, 0), frame_m)
                    sl.data.transform(__import__('mathutils').Matrix.Translation((s * w / 4, -face_y * .03, h * k / 8)))
                    sl.location = sh.location; sl.rotation_euler = sh.rotation_euler
                    o.append(sl)
    return o


def apply_all():
    """Apply object transforms so instancing/rotations export cleanly."""
    pass


# ------------------------------------------------------------------ 1) MASIA (exterior concept)
def masia():
    reset()
    stone = tex_mat('Stone', 'old_stone_wall', 0xe9dcc6, .9)
    sand = flat('Sandstone', 0xcdb795, .85)
    roof = tex_mat('RoofTiles', 'clay_roof_tiles_02', None, .8)
    wood = tex_mat('Wood', 'weathered_brown_planks', 0x9b7a58, .8)
    gravel = tex_mat('Gravel', 'gravelly_sand', 0xdcd5c9, .95)
    terra = tex_mat('Terracotta', 'terracotta_floor_tiles', None, .8)
    linen = tex_mat('Linen', 'rough_linen', 0xeee6d8, .9, diff=False)
    shutter = flat('Shutter', 0x6f8a7b, .6)
    glass = flat('GlassDark', 0x1d2529, .12)
    iron = flat('Iron', 0x1e1e1e, .5, .6)
    bulb = flat('Bulb', 0xffe2a8, .4, emit=0xffc982, strength=6)
    clay = flat('ClayPot', 0xb0623f, .8)
    plaster = tex_mat('Plaster', 'white_plaster_02', 0xf0e6d6, .9)

    ground(); fields(); hills()
    plane('Courtyard', -14, 16, -10, 6, 0.0, gravel, 3.0)
    # main house
    gable_wall('House', 16, 10, 7.2, 9.6, V(0, 11, 0), stone, 2.6)
    gable_roof('Roof', 16, 10, 7.2, 9.6, V(0, 11, 0), roof, over=.55, uv=2.0)
    box('Chimney', (.9, .9, 2.0), V(4.5, 13.5, 8.4), plaster, 1.5)
    box('ChimCap', (1.15, 1.15, .14), V(4.5, 13.5, 10.4), roof, 1.0)
    box('Plinth', (16.1, .25, .45), V(0, 6.0, 0), sand, 1.0)
    box('Cornice', (16.4, .35, .22), V(0, 6.0, 7.0), sand, 1.0)
    # arched door with voussoirs
    arch_opening('DoorSurround', 2.7, 3.7, .12, V(0, 5.97, 0), sand)
    arch_opening('Door', 2.1, 3.3, .12, V(0, 5.93, 0), wood)
    for x in (-5.6, -2.9, 2.9, 5.6):
        window(f'W0{x}', x, 6.0, 1.05, 1.0, 1.45, -1, shutter, sand, glass)
    for x in (-5.6, -2.9, 0, 2.9, 5.6):
        window(f'W1{x}', x, 6.0, 4.05, 1.0, 1.6, -1, shutter if x else None, sand, glass)
    # small balcony on the centre window
    box('Balc', (1.8, .7, .12), V(0, 5.65, 3.95), sand, .8)
    for i in range(10):
        cyl('BalcBar', .013, .9, V(-.8 + i * .178, 5.36, 4.07), iron, seg=6)
    box('BalcRail', (1.8, .05, .04), V(0, 5.36, 4.97), iron)
    for x in (-3.4, 0, 3.4):
        window(f'Wg{x}', x, 6.0, 6.05, .62, .78, -1, None, sand, glass, arched=True)
    # porch (porxo) on the east side
    plane('PorchFloor', 8.0, 14.6, 6.0, 13.4, .02, terra, 1.2)
    for y in (6.5, 9.9, 13.0):
        box(f'Pillar{y}', (.62, .62, 3.25), V(14.2, y, 0), stone, 1.2)
    box('Beam', (.3, 7.4, .36), V(14.2, 9.75, 3.25), wood, 1.0)
    # lean-to roof from the house wall (x=8, z=4.6) down to x=14.7, z=3.6
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((8.0, 5.8, 4.65), (14.8, 5.8, 3.6), (14.8, 13.7, 3.6), (8.0, 13.7, 4.65))]
    f = bm.faces.new(vs); ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=V(0, 0, .16), verts=[e for e in ex['geom'] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    uvl = bm.loops.layers.uv.verify()
    for fc in bm.faces:
        for l in fc.loops: l[uvl].uv = (l.vert.co.y / 2, (14.8 - l.vert.co.x) / 2)
    mesh_obj('PorchRoof', bm, roof)
    for y in (6.3, 8.2, 10.1, 12.0, 13.5):
        box(f'Rafter{y}', (6.8, .14, .18), V(11.4, y, 3.9), wood, .8, 0).rotation_euler = (0, math.atan2(1.05, 6.8), 0)
    box('PorchWall', (6.6, .45, 3.6), V(11.3, 13.45, 0), stone, 2.0)
    # long table + chairs under the porch
    box('TableTop', (1.0, 4.6, .06), V(11.2, 9.75, .74), wood, .8)
    for dx in (-.4, .4):
        for dy in (-2.1, 2.1):
            box('Leg', (.07, .07, .74), V(11.2 + dx, 9.75 + dy, 0), wood)
    box('Runner', (.36, 4.4, .01), V(11.2, 9.75, .8), linen, .5)
    chair = import_ph('dining_chair_02', 2600)
    for i in range(4):
        y = 8.1 + i * 1.1
        instance(chair, V(10.35, y, 0), math.radians(-90))
        instance(chair, V(12.05, y, 0), math.radians(90))
    for y in (8.6, 10.9):
        cyl('Vase', .07, .22, V(11.2, y, .8), clay, 10)
        sphere('Posy', .14, V(11.2, y, 1.06), vcol_mat('Foliage'), sub=1)
    # courtyard: low wall + gate, well, bench, pots
    for (x0, x1, y0, y1) in ((-14.3, -2.0, -10.3, -9.8), (2.0, 16.3, -10.3, -9.8), (-14.3, -13.8, -10.3, 6.0), (15.8, 16.3, -10.3, 13.6)):
        poly_prism('LowWall', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0, 1.0, stone, 1.6)
        box('Coping', (x1 - x0 + .1, y1 - y0 + .1, .08), V((x0 + x1) / 2, (y0 + y1) / 2, 1.0), sand, .8)
    for x in (-2.25, 2.25):
        box(f'GatePier{x}', (.55, .55, 1.7), V(x, -10.05, 0), stone, 1.2)
        box(f'GateCap{x}', (.7, .7, .1), V(x, -10.05, 1.7), sand)
        cyl(f'GatePot{x}', .2, .34, V(x, -10.05, 1.8), clay, 12, r2=.27)
        shrub(int(abs(x) * 10) + 40, .26).location = V(x, -10.05, 2.0)
    cyl('Well', .85, .85, V(-7.0, -3.0, 0), stone, 20, 1.4)
    cyl('WellRim', .92, .09, V(-7.0, -3.0, .85), sand, 20)
    tube('WellArch', [V(-7.7, -3.0, .9), V(-7.6, -3.0, 1.9), V(-7.0, -3.0, 2.25), V(-6.4, -3.0, 1.9), V(-6.3, -3.0, .9)], [.025] * 5, iron, seg=5)
    box('Bench', (2.2, .45, .1), V(-5.4, 5.35, .42), sand, .8)
    for x in (-6.3, -4.5):
        box('BenchLeg', (.3, .4, .42), V(x, 5.35, 0), sand)
    plant = import_ph('potted_plant_02', 5000)
    for x in (-1.85, 1.85):
        instance(plant, V(x, 5.25, 0), 0, 1.1)
    for x in (-12.5, 13.0):
        cyl('BigPot', .35, .6, V(x, 4.9, 0), clay, 14, r2=.45)
        shrub(int(x) + 60, .5, 0x3c5531, 0x8a9a5a).location = V(x, 4.9, .55)
    lavender_row('LavL', -7.6, -2.8, 5.35 - .9, 1)
    lavender_row('LavR', 2.8, 7.6, 5.35 - .9, 2)
    lavender_row('LavWallL', -13.2, -3.2, -9.2, 3)
    lavender_row('LavWallR', 3.2, 15.2, -9.2, 4)
    # festoon lights over the courtyard
    for x in (-9.0, -3.0, 3.0, 9.0):
        cyl('Pole', .05, 3.6, V(x, -5.0, 0), wood, 8)
    cable = flat('Cable', 0x222222, .6)
    for x0, x1 in ((-9, -3), (-3, 3), (3, 9)):
        festoon('Fest', V(x0, -5, 3.55), V(x1, -5, 3.55), .35, 9, bulb, cable)
    for x in (-9.0, -3.0, 3.0, 9.0):
        festoon('Fest', V(x, -5, 3.55), V(x * .8, 5.9, 3.5), .5, 14, bulb, cable)
    # trees
    ol = olive(1)
    for (x, y, r, s) in ((-10.5, -6.5, .3, 1), (10.5, -6.2, 2.1, 1.05), (-11.2, 1.8, 4.0, .95), (6.5, -2.2, 1.0, .85)):
        instance(ol, V(x, y, 0), r, s)
    cy = cypress(3)
    for i in range(1, 7):
        for x in (-3.3, 3.3):
            instance(cy, V(x + random.Random(i).uniform(-.1, .1), -12.5 - i * 6.5, 0), i, .9 + .08 * (i % 3))
    for (x, y) in ((-16.8, 14.5), (17.2, 15.5), (-16.8, 9.0)):
        instance(cy, V(x, y, 0), 0, 1.05)
    pn = pine(5)
    for (x, y, s) in ((-26, 20, 1.0), (24, 24, 1.15), (-34, -4, .9), (32, -12, 1.05), (-22, -30, .95), (27, -38, 1.0), (0, 34, 1.1)):
        instance(pn, V(x, y, 0), x, s)
    park(ol, cy, pn)
    plane('Track', -2.0, 2.0, -60, -10.3, 0.0, gravel, 3.0)
    drop_source(chair) if False else None
    meta = dict(
        id='masia', far=420, fog=[0xd9cdb8, 60, 230],
        sky=dict(day=[0x7fa7cf, 0xf1d9b8], night=[0x0d1626, 0x2a2f45]),
        sun=dict(dir=t3(-.55, -.7, .45), day=2.6, night=.08, color=0xffe0b8),
        hemi=dict(day=[0xcfe0f0, 0x6a5a40, 1.15], night=[0x3a4a70, 0x101010, .35]),
        lamps=dict(mat='Bulb', day=0.6, night=9),
        points=[dict(p=t3(0, -5, 3.2), c=0xffc27a, i=0, n=14, d=16), dict(p=t3(11.2, 9.75, 3.0), c=0xffc27a, i=0, n=10, d=10)],
        shadow=dict(size=46, center=t3(1, 0, 0)),
        eye=1.65, speed=3.2,
        walk=[[*t3(-13.4, 5.4)[0::2], *t3(15.4, -9.4)[0::2]], [*t3(8.2, 13.0)[0::2], *t3(15.4, 5.0)[0::2]], [*t3(-1.6, -9.0)[0::2], *t3(1.6, -60)[0::2]]],
        block=dict(
            circles=[[*t3(-7, -3)[0::2], 1.05], [*t3(-10.5, -6.5)[0::2], .45], [*t3(10.5, -6.2)[0::2], .45], [*t3(-11.2, 1.8)[0::2], .45], [*t3(6.5, -2.2)[0::2], .4],
                     [*t3(-9, -5)[0::2], .2], [*t3(-3, -5)[0::2], .2], [*t3(3, -5)[0::2], .2], [*t3(9, -5)[0::2], .2],
                     [*t3(-12.5, 4.9)[0::2], .55], [*t3(13, 4.9)[0::2], .55], [*t3(-1.85, 5.25)[0::2], .45], [*t3(1.85, 5.25)[0::2], .45]]
                    + [[*t3(x, -12.5 - i * 6.5)[0::2], .6] for i in range(1, 7) for x in (-3.3, 3.3)],
            rects=[[*t3(9.7, 7.4)[0::2], *t3(12.7, 12.1)[0::2]], [*t3(13.85, 5.0)[0::2], *t3(14.55, 13.4)[0::2]], [*t3(-6.6, 5.1)[0::2], *t3(-4.2, 6)[0::2]],
                   [*t3(-7.9, 4.1)[0::2], *t3(-2.5, 4.8)[0::2]], [*t3(2.5, 4.1)[0::2], *t3(7.9, 4.8)[0::2]],
                   [*t3(-13.4, -9.5)[0::2], *t3(-2.8, -8.9)[0::2]], [*t3(2.8, -9.5)[0::2], *t3(15.4, -8.9)[0::2]]]),
        views=[
            dict(id='entrada', es='Entrada', ca='Entrada', en='Entrance', p=t3(0, -15.5, 0), look=t3(0, 6, 3.0)),
            dict(id='patio', es='Patio', ca='Pati', en='Courtyard', p=t3(-4.5, -6.5, 0), look=t3(2, 6, 3)),
            dict(id='porche', es='Porche', ca='Porxo', en='Porch', p=t3(13.2, 5.2, 0), look=t3(10.2, 12, 1.2)),
            dict(id='fachada', es='Fachada', ca='Façana', en='Façade', p=t3(5.5, -3.0, 0), look=t3(-1.0, 6, 4.0)),
            dict(id='jardin', es='Jardín', ca='Jardí', en='Garden', p=t3(12.5, -8.0, 0), look=t3(-6, 3, 2.0)),
        ],
        start='entrada',
    )
    export('masia', meta)


# ------------------------------------------------------------------ 2) HOTEL ROOM (interior concept)
def habitacion():
    reset()
    W, D, H, RISE = 5.4, 6.6, 2.95, .42
    x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2
    plaster = tex_mat('Plaster', 'white_plaster_02', 0xfffcf6, .92)
    stone = tex_mat('Stone', 'old_stone_wall', 0xf0e6d6, .9)
    terra = tex_mat('Terracotta', 'terracotta_floor_tiles', 0xfff0e2, .75)
    oak = tex_mat('Oak', 'oak_veneer_01', 0xe9d6bf, .55)
    linen = tex_mat('Linen', 'rough_linen', 0xf3efe8, .95, diff=False)
    linen_t = tex_mat('LinenTerra', 'rough_linen', 0xb5694a, .95, diff=False)
    linen_s = tex_mat('LinenSage', 'rough_linen', 0x8e9e83, .95, diff=False)
    rugm = tex_mat('Rug', 'rough_linen', 0xc4ad8a, .98, diff=False)
    glass = flat('Glass', 0xb9d3dc, .05, alpha=.18)
    frame = flat('Frame', 0x3e4b52, .45)
    iron = flat('Iron', 0x1e1e1e, .5, .6)
    shade = flat('Shade', 0xf3e6cf, .7, emit=0xffd9a0, strength=1.5)
    ceramic = flat('Ceramic', 0xe8e1d4, .35)
    sea = flat('Sea', 0x2f6f86, .12)
    brass = flat('Brass', 0xb08d57, .3, .8)
    FZ = 6.0  # room on an upper floor: the view looks down to the sea
    Z = lambda z: z + FZ
    plane('Floor', x0, x1, y0, y1, Z(0), terra, 1.0)
    # walls (inner faces at the room bounds, .25 thick), north wall with the balcony door opening (x -.75..+.75, h 2.45)
    T = .25; dw, dh = 1.5, 2.45
    box('WallS', (W + 2 * T, T, H), V(0, y0 - T / 2, Z(0)), plaster, 2.0)
    box('WallW', (T, D, H), V(x0 - T / 2, 0, Z(0)), stone, 2.2)
    box('WallE', (T, D, H), V(x1 + T / 2, 0, Z(0)), plaster, 2.0)
    box('WallNl', ((W - dw) / 2 + T, T, H), V(x0 - T + ((W - dw) / 2 + T) / 2, y1 + T / 2, Z(0)), plaster, 2.0)
    box('WallNr', ((W - dw) / 2 + T, T, H), V(x1 + T - ((W - dw) / 2 + T) / 2, y1 + T / 2, Z(0)), plaster, 2.0)
    box('WallNt', (dw, T, H - dh), V(0, y1 + T / 2, Z(dh)), plaster, 2.0)
    # segmental vault (spans x, runs along y) + end lunettes
    bm = bmesh.new(); nseg = 16
    R = (W * W / 4 + RISE * RISE) / (2 * RISE); zc = H + RISE - R
    rows = []
    for yy in (y0 - T, y1 + T):
        rows.append([bm.verts.new((x0 + W * i / nseg, yy, Z(zc + math.sqrt(max(0, R * R - (x0 + W * i / nseg) ** 2))))) for i in range(nseg + 1)])
    for i in range(nseg):
        bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    for yy in (y0, y1):
        vs = [bm.verts.new((x0 + W * i / nseg, yy, Z(zc + math.sqrt(max(0, R * R - (x0 + W * i / nseg) ** 2))))) for i in range(nseg + 1)]
        bm.faces.new(vs + [bm.verts.new((x1, yy, Z(H))), bm.verts.new((x0, yy, Z(H)))][::-1] if False else vs[::-1])
    mesh_obj('Vault', bm, plaster, 2.0, smooth=True)
    for x in (-1.8, 0, 1.8):
        pass
    # balcony door: two glazed leaves, one swung open
    for s, ang in ((-1, -100), (1, 0)):
        leaf = box(f'Leaf{s}', (dw / 2, .05, dh), V(0, 0, 0), glass)
        fr = [box(f'LeafF{s}{k}', sz, V(*p), frame) for k, (sz, p) in enumerate((
            ((dw / 2, .07, .07), (0, 0, 0)), ((dw / 2, .07, .07), (0, 0, dh - .07)), ((.07, .07, dh), (-dw / 4 + .035, 0, 0)), ((.07, .07, dh), (dw / 4 - .035, 0, 0)),
            ((dw / 2, .04, .04), (0, 0, dh * .55))))]
        g = join([leaf] + fr, f'DoorLeaf{s}')
        from mathutils import Matrix
        g.data.transform(Matrix.Translation((-s * dw / 4, 0, 0)))
        g.location = V(s * dw / 2, y1 + .05, Z(0)); g.rotation_euler = (0, 0, math.radians(s * ang))
    # balcony
    plane('BalcFloor', -1.6, 1.6, y1 + T, y1 + 1.7, Z(0), terra, 1.0)
    box('BalcSlab', (3.3, 1.5, .18), V(0, y1 + T + .72, Z(-.18)), plaster, 1.5)
    box('BalcRail', (3.2, .05, .05), V(0, y1 + 1.66, Z(1.0)), iron)
    for i in range(23):
        cyl('BalcBar', .012, 1.0, V(-1.57 + i * .143, y1 + 1.66, Z(0)), iron, seg=6)
    for x in (-1.6, 1.6):
        box('BalcSide', (.05, 1.45, .05), V(x, y1 + T + .72, Z(1.0)), iron)
        for i in range(9):
            cyl('BalcBar', .012, 1.0, V(x, y1 + T + .1 + i * .16, Z(0)), iron, seg=6)
    cyl('BalcPot', .2, .38, V(1.25, y1 + 1.35, Z(0)), flat('ClayPot', 0xb0623f, .8), 12, r2=.26)
    lavender_row('BalcLav', 1.25, 1.25, y1 + 1.35, 9).location = V(0, 0, Z(.3))
    box('BalcTable', (.55, .55, .03), V(-.85, y1 + 1.05, Z(.7)), iron)
    cyl('BalcLeg', .025, .7, V(-.85, y1 + 1.05, Z(0)), iron, 6)
    # bed against the stone wall (head west)
    bx0, bx1, by = x0 + .02, x0 + 2.18, 0.0
    box('Headboard', (.08, 2.3, 1.25), V(x0 + .04, by, Z(0)), oak, 1.0)
    box('BedBase', (2.12, 1.9, .32), V((bx0 + bx1) / 2 + .04, by, Z(0)), oak, 1.0)
    soft('Mattress', (2.04, 1.82, .24), V((bx0 + bx1) / 2 + .04, by, Z(.32)), linen, .06)
    soft('Duvet', (1.45, 2.0, .12), V(bx1 - .72, by, Z(.5)), linen, .05)
    soft('Throw', (.55, 2.02, .06), V(bx1 - .38, by, Z(.6)), linen_t, .03)
    for s in (-1, 1):
        p = soft('Pillow', (.42, .72, .2), V(x0 + .36, by + s * .45, Z(.56)), linen, .09); p.rotation_euler = (0, math.radians(-14), 0)
    c = soft('Cushion', (.18, .5, .36), V(x0 + .66, by, Z(.58)), linen_s, .08); c.rotation_euler = (0, math.radians(-10), 0)
    nst = import_ph('side_table_01', 2400)
    for s in (-1, 1):
        y = by + s * 1.32
        o = instance(nst, V(x0 + .3, y, Z(0)), math.radians(90), .85)
        cyl('LampBase', .09, .3, V(x0 + .3, y, Z(.47)), ceramic, 14, r2=.06)
        cyl('LampShade', .17, .2, V(x0 + .3, y, Z(.77)), shade, 18, r2=.12)
    box('Rug', (1.6, 2.4, .012), V(x0 + 2.9, 0, Z(0)), rugm, .8, bevel=.004)
    # desk + mirror + chair (east wall), wardrobe (south-east), armchair + coffee table (by the balcony)
    box('DeskTop', (.55, 1.3, .04), V(x1 - .3, -1.0, Z(.74)), oak, .8)
    for dy in (-.6, .6):
        box('DeskLeg', (.5, .04, .74), V(x1 - .3, -1.0 + dy, Z(0)), oak)
    box('Mirror', (.03, .8, 1.0), V(x1 - .02, -1.0, Z(1.15)), flat('MirrorGlass', 0xcfd8dc, .02, .9))
    box('MirrorF', (.02, .86, 1.06), V(x1 - .01, -1.0, Z(1.12)), brass)
    ch = import_ph('dining_chair_02', 2600)
    instance(ch, V(x1 - .85, -1.0, Z(0)), math.radians(-90))
    box('Wardrobe', (.62, 1.35, 2.3), V(x1 - .31, -2.55, Z(0)), oak, 1.0)
    for dy in (-.3, .3):
        box('WHandle', (.03, .02, .3), V(x1 - .63, -2.55 + dy * .25, Z(1.05)), brass)
    arm = import_ph('modern_arm_chair_01', 4000)
    instance(arm, V(1.55, 2.0, Z(0)), math.radians(-150))
    ct = import_ph('coffee_table_round_01', 2500)
    instance(ct, V(.55, 1.95, Z(0)), 0, .5)
    vase = import_ph('ceramic_vase_01', 1500)
    instance(vase, V(x1 - .3, -.55, Z(.78)), 0, 1.0)
    plant = import_ph('potted_plant_02', 5000)
    instance(plant, V(x1 - .45, y1 - .45, Z(0)), 0, 1.0)
    # entry door (south wall, closed)
    box('EntryDoor', (.95, .06, 2.15), V(1.3, y0 + .02, Z(0)), oak, 1.0)
    box('EntryFrame', (1.1, .04, 2.25), V(1.3, y0 + .005, Z(0)), frame)
    cyl('Knob', .03, .05, V(1.7, y0 + .07, Z(1.0)), brass, 10).rotation_euler = (math.pi / 2, 0, 0)
    # wall art (abstract colour blocks, own)
    box('Art', (.9, .03, .6), V(-.9, y0 + .02, Z(1.4)), flat('ArtA', 0xc98a5a, .8))
    box('Art2', (.5, .031, .6), V(-.2, y0 + .02, Z(1.4)), flat('ArtB', 0x7fa6a3, .8))
    # ceiling lights (pendant)
    cyl('PendCord', .006, .7, V(.4, 0, Z(H + RISE - .7)), iron, 5)
    sphere('Pendant', .16, V(.4, 0, Z(H + RISE - .82)), shade, sub=2, sq=(1, 1, .7))
    # exterior: facade below the balcony, sea, headland, village hints
    box('Facade', (14, .3, FZ - .2 + .4), V(0, y1 + T - .15, -.4), plaster, 3.0)
    for s_ in (-1, 1):
        box('FacadeSide', (4.1, .3, H + RISE + .6), V(s_ * (x1 + T + 2.05), y1 + T - .15, Z(-.2)), plaster, 3.0)
    box('FacadeTop', (W + 2 * T, .3, .6), V(0, y1 + T - .15, Z(H)), plaster, 3.0)
    box('Eave', (14.4, .6, .14), V(0, y1 + T + .1, Z(H + RISE + .3)), flat('Eaves', 0xe9e2d6, .8))
    plane('SeaPl', -400, 400, 30, 600, -.4, sea, 8)
    ground(200, 'leafy_grass', 4.0).location = V(0, -86, -.4)
    plane('Beach', -400, 400, 14, 30.5, -.38, flat('Sand', 0xd9c7a2, .95))
    h = hills(23, 140, 260, 40, 0x6b7350, 0x9a8f67, seg=60, rings=4)
    h.scale = (1, 1, 1)
    pn = pine(6, 9)
    for (x, y) in ((-9, 8), (10, 10), (-17, 12), (19, 7), (-26, 9), (-30, 13)):
        instance(pn, V(x, y, -.4), x, .85)
    ol_ = olive(7)
    for (x, y) in ((-7, 5.5), (8, 6), (14, 4.5), (-13, 5)):
        instance(ol_, V(x, y, -.4), x, 1.0)
    park(ol_)
    park(pn)
    meta = dict(
        id='habitacion', far=700, fog=[0xdfe7ec, 120, 650], interior=True,
        sky=dict(day=[0x6f9cc8, 0xe8eef0], night=[0x0b1322, 0x263046]),
        sun=dict(dir=t3(.35, .9, .55), day=2.4, night=.05, color=0xfff0da),
        hemi=dict(day=[0xeef2f7, 0x9a8a76, 1.35], night=[0x334060, 0x151010, .3]),
        lamps=dict(mat='Shade', day=.3, night=3.0),
        points=[dict(p=t3(x0 + .3, -1.32, Z(.95)), c=0xffcf8a, i=0, n=3.2, d=5), dict(p=t3(x0 + .3, 1.32, Z(.95)), c=0xffcf8a, i=0, n=3.2, d=5),
                dict(p=t3(.4, 0, Z(2.7)), c=0xffd9a8, i=1.2, n=4.0, d=8)],
        shadow=dict(size=16, center=t3(0, 1, Z(0))),
        eye=Z(1.6), speed=1.6, floorY=Z(0),
        walk=[[*t3(x0 + .32, y1 - .32)[0::2], *t3(x1 - .32, y0 + .32)[0::2]], [*t3(-.6, y1 + 1.5)[0::2], *t3(.6, y1 - .4)[0::2]], [*t3(-1.35, y1 + 1.5)[0::2], *t3(1.35, y1 + .45)[0::2]]],
        block=dict(circles=[[*t3(1.55, 2.0)[0::2], .55], [*t3(.55, 1.95)[0::2], .45], [*t3(x1 - .45, y1 - .45)[0::2], .4], [*t3(1.25, y1 + 1.35)[0::2], .3], [*t3(-.85, y1 + 1.05)[0::2], .35]],
                   rects=[[*t3(x0, 1.15)[0::2], *t3(x0 + 2.25, -1.15)[0::2]], [*t3(x0, 1.7)[0::2], *t3(x0 + .6, -1.7)[0::2]],
                          [*t3(x1 - 1.15, -.3)[0::2], *t3(x1, -1.7)[0::2]], [*t3(x1 - .65, -1.85)[0::2], *t3(x1, y0)[0::2]]]),
        views=[
            dict(id='entrada', es='Entrada', ca='Entrada', en='Entrance', p=t3(1.2, y0 + .6, Z(0)), look=t3(-1.0, 1.5, Z(1.1))),
            dict(id='cama', es='Cama', ca='Llit', en='Bed', p=t3(1.4, -.3, Z(0)), look=t3(x0, 0, Z(.8))),
            dict(id='balcon', es='Balcón', ca='Balcó', en='Balcony', p=t3(-.3, y1 + .25, Z(0)), look=t3(-.3, 40, Z(-2.5))),
            dict(id='ventana', es='Rincón de lectura', ca='Racó de lectura', en='Reading nook', p=t3(-1.6, -2.4, Z(0)), look=t3(1.2, 3.2, Z(1.0))),
        ],
        start='entrada',
    )
    export('habitacion', meta)


# ------------------------------------------------------------------ 3) VILLA WITH POOL (exterior + living room concept)
def villa():
    reset()
    render = tex_mat('Render', 'white_plaster_02', 0xf4f0ea, .9)
    inner = flat('InnerWall', 0xefebe4, .92)
    oak = tex_mat('Oak', 'oak_veneer_01', 0xe2c8a8, .55)
    deck = tex_mat('Deck', 'weathered_brown_planks', 0xd9b58e, .8)
    pavers = tex_mat('Pavers', 'concrete_pavers_02', 0xf3eee6, .9)
    gravel = tex_mat('Gravel', 'gravelly_sand', 0xdcd5c9, .95)
    linen = tex_mat('Linen', 'rough_linen', 0xf1ece3, .95, diff=False)
    rugm = tex_mat('Rug', 'rough_linen', 0xb9a487, .98, diff=False)
    glass = flat('Glass', 0xa9c4cc, .04, alpha=.2)
    frame = flat('Alu', 0x2b2e31, .35, .6)
    water = flat('Water', 0x3aa6bd, .04, alpha=.82)
    basin = flat('PoolTile', 0x8fd0d8, .3)
    teak = tex_mat('Teak', 'oak_veneer_01', 0x9a6a45, .6, normal=False)
    shade = flat('Shade', 0xf3e6cf, .7, emit=0xffd9a0, strength=1.2)
    stone = tex_mat('Stone', 'old_stone_wall', 0xece2d2, .9)
    ground(hole=(-6.0, 4.0, -7.2, -3.2)); hills(25, 80, 170, 22, 0x66734a, 0xa7986a)
    # plot: lawn is the ground; deck + paths
    for (a, b, c, d) in ((-9, 9, -9.4, -.01), ):
        plane('DeckPl', a, b, c, d, .05, deck, 1.4)
    plane('Path', -1.0, 1.0, -22, -9.4, .02, pavers, 1.2)
    # pool basin x -6..4, y -7.2..-3.2 (cut into the deck: basin walls + water)
    px0, px1, py0, py1, pd = -6.0, 4.0, -7.2, -3.2, 1.4
    plane('PoolFloor', px0, px1, py0, py1, -pd, basin, 1)
    for (a, b, c, d) in ((px0, px1, py0, py0), (px0, px1, py1, py1), (px0, px0, py0, py1), (px1, px1, py0, py1)):
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((a, c, -pd), (b, d, -pd), (b, d, .06), (a, c, .06))]; bm.faces.new(vs)
        mesh_obj('PoolWall', bm, basin, 1)
    plane('Water', px0, px1, py0, py1, -.12, water)
    for (a, b, c, d) in ((px0 - .35, px1 + .35, py0 - .35, py0), (px0 - .35, px1 + .35, py1, py1 + .35), (px0 - .35, px0, py0, py1), (px1, px1 + .35, py0, py1)):
        box('Coping', (b - a, d - c, .05), V((a + b) / 2, (c + d) / 2, .05), pavers, 1.0)
    # the deck plane covers the pool area: hide it there by splitting -> simpler: draw deck strips around the pool instead
    bpy.data.objects.remove(bpy.data.objects['DeckPl'])
    for (a, b, c, d) in ((-9, 9, -9.4, py0 - .35), (-9, 9, py1 + .35, -.01), (-9, px0 - .35, py0 - .35, py1 + .35), (px1 + .35, 9, py0 - .35, py1 + .35)):
        plane('Deck', a, b, c, d, .05, deck, 1.4)
    # house: ground floor x -7..7, y 0..8, h 3.2 (hollow, open living space), roof slab, upper volume x -7..1
    X0, X1, Y0, Y1, H = -7.0, 7.0, 0.0, 8.0, 3.2; T = .3
    plane('InFloor', X0, X1, Y0, Y1, .06, oak, 1.6)
    box('SlabRoof', (X1 - X0 + .6, Y1 - Y0 + .6, .35), V(0, (Y0 + Y1) / 2, H), render, 3)
    box('WallN', (X1 - X0, T, H), V(0, Y1 - T / 2, 0), render, 3)
    box('WallW', (T, Y1 - Y0, H), V(X0 + T / 2, (Y0 + Y1) / 2, 0), render, 3)
    box('WallE', (T, Y1 - Y0, H), V(X1 - T / 2, (Y0 + Y1) / 2, 0), render, 3)
    box('WallSe', (4.2, T, H), V(X1 - 2.1, Y0 + T / 2, 0), render, 3)  # solid part x 2.8..7
    # inner faces (lighter paint) to avoid the exterior texture inside
    for (sz, p) in (((X1 - X0 - .62, .02, H), (0, Y1 - T - .011, 0)), ((.02, Y1 - Y0 - .62, H), (X0 + T + .011, 4, 0)), ((.02, Y1 - Y0 - .62, H), (X1 - T - .011, 4, 0))):
        box('Inner', sz, V(*p), inner)
    plane('Ceiling', X0 + .3, X1 - .3, Y0 + .3, Y1 - .3, H - .002, inner)
    # glazing x -6.7..2.8 with sliding panels; one panel open at x -1.3..0.6
    panels = [(-6.7, -4.8), (-4.8, -2.9), (-2.9, -1.3), (0.6, 2.8)]
    for a, b in panels:
        box('Glaz', (b - a, .04, H - .1), V((a + b) / 2, Y0 + .1, .06), glass)
        box('Mull', (.06, .1, H), V(a, Y0 + .1, 0), frame)
    box('Mull', (.06, .1, H), V(2.8, Y0 + .1, 0), frame)
    box('SlidOpen', (1.9, .04, H - .1), V(-2.15, Y0 + .2, .06), glass)  # slid behind the -2.9..-1.3 panel
    box('Head', (9.6, .12, .1), V(-1.95, Y0 + .1, H - .1), frame)
    box('Sill', (9.6, .12, .06), V(-1.95, Y0 + .1, 0), frame)
    # upper volume + timber screen + terrace railing
    box('Upper', (8.0, 6.0, 2.9), V(-3.0, 5.0, H + .35), render, 3)
    box('UpperRoof', (8.4, 6.4, .25), V(-3.0, 5.0, H + 3.25), render, 3)
    box('UpGlass', (5.0, .04, 1.9), V(-3.6, 1.99, H + .7), flat('GlassDark', 0x2a3438, .1))
    for i in range(26):
        box('Slat', (.06, .12, 2.6), V(-6.6 + i * .3, 1.86, H + .4), teak, .8)
    box('Parapet', (6.0, .02, 1.0), V(4.0, -.2, H + .35), glass)
    box('ParapetE', (.02, 8.4, 1.0), V(7.0, 4.0, H + .35), glass)
    box('Pergola', (5.6, .14, .14), V(4.2, .3, H + 2.6), teak)
    for x in (1.6, 6.8):
        box('PergPost', (.12, .12, 2.6), V(x, .3, H + .35), teak)
    for i in range(12):
        box('PergSlat', (.08, 5.0, .1), V(1.6 + i * .47, 2.8, H + 2.74), teak)
    # interior furniture: sofa + rug + coffee table + armchair (living), table + chairs (dining), island (kitchen)
    fab = tex_mat('Fabric', 'rough_linen', 0xd6ccbc, .95, diff=False)
    sx, sy = -4.6, 4.75  # own sofa: base + seat + back cushions + arms (faces south, towards the garden)
    box('SofaBase', (2.6, .95, .22), V(sx, sy, .1), oak, .8, bevel=.02)
    for k in (-1, 0, 1):
        soft('SofaSeat', (.8, .82, .2), V(sx + k * .82, sy - .04, .32), fab, .07)
        b_ = soft('SofaBack', (.8, .22, .5), V(sx + k * .82, sy + .36, .42), fab, .09); b_.rotation_euler = (math.radians(-8), 0, 0)
    for k in (-1, 1):
        soft('SofaArm', (.2, .95, .55), V(sx + k * 1.36, sy, .1), fab, .08)
    for k, c_ in ((-1, 0xb5694a), (1, 0x8e9e83)):
        soft('SofaPillow', (.42, .14, .42), V(sx + k * .9, sy + .18, .52), tex_mat(f'Pil{c_}', 'rough_linen', c_, .95, diff=False), .07).rotation_euler = (math.radians(-12), 0, 0)
    # sideboard + vases + art (north wall), floor lamp, bookshelf (west wall)
    box('Sideboard', (2.6, .45, .7), V(-4.6, 7.45, .06), oak, .8, bevel=.01)
    box('ArtV1', (1.3, .03, .9), V(-5.0, 7.68, 1.25), flat('ArtA', 0xc98a5a, .8))
    box('ArtV2', (.7, .031, .9), V(-3.85, 7.68, 1.25), flat('ArtB', 0x7fa6a3, .8))
    cyl('FLampP', .015, 1.55, V(-6.25, 5.3, .06), frame, 6)
    cyl('FLampS', .22, .28, V(-6.25, 5.3, 1.55), shade, 18, r2=.17)
    box('ShelfL', (.35, .04, 2.2), V(-6.65, 1.3, .06), oak); box('ShelfR', (.35, .04, 2.2), V(-6.65, 3.3, .06), oak)
    rnd_ = random.Random(8)
    for k in range(5):
        box('Shelf', (.35, 2.0, .03), V(-6.65, 2.3, .06 + k * .52), oak)
        x_ = 1.4
        while x_ < 3.15 and k < 4:
            w_ = rnd_.uniform(.03, .06); hh = rnd_.uniform(.22, .34)
            if rnd_.random() < .8:
                box('Book', (.24, w_, hh), V(-6.65, x_, .09 + k * .52), flat(f'Book{k % 3}', (0xb5694a, 0x6f8a7b, 0xd9cdb8)[(int(x_ * 10)) % 3], .8))
            x_ += w_ + .005
    box('RugIn', (3.4, 2.4, .012), V(-4.6, 3.1, .06), rugm, .8, bevel=.004)
    ct = import_ph('coffee_table_round_01', 2500)
    instance(ct, V(-4.6, 3.0, .06), 0, .7)
    arm = import_ph('modern_arm_chair_01', 4000)
    instance(arm, V(-2.6, 2.4, .06), math.radians(120))
    box('DinTop', (2.2, 1.0, .05), V(1.2, 4.6, .8), oak, .8)
    for dx in (-.95, .95):
        box('DinLeg', (.08, .8, .74), V(1.2 + dx, 4.6, .06), oak)
    ch = import_ph('dining_chair_02', 2600)
    for dx in (-.6, .6):
        instance(ch, V(1.2 + dx, 3.85, .06), 0)
        instance(ch, V(1.2 + dx, 5.35, .06), math.pi)
    box('Island', (2.6, .9, .9), V(4.9, 4.6, .06), flat('KitWhite', 0xefede8, .4), 1)
    box('IslandTop', (2.7, 1.0, .04), V(4.9, 4.6, .96), oak, .8)
    box('KitRun', (3.8, .65, .9), V(4.8, 7.35, .06), flat('KitWhite', 0xefede8, .4), 1)
    box('KitTop', (3.8, .68, .04), V(4.8, 7.35, .96), oak, .8)
    box('KitTall', (1.2, .65, 2.4), V(6.15, 7.35, .06), oak, 1)
    for x in (4.0, 5.8):
        cyl('PendC', .006, 1.2, V(x, 4.6, H - 1.2), frame, 5)
        sphere('Pend', .13, V(x, 4.6, H - 1.3), shade, sub=2, sq=(1, 1, .7))
    plant = import_ph('potted_plant_02', 5000)
    instance(plant, V(-6.3, 7.2, .06), 0, 1.2)
    instance(plant, V(2.3, .8, .06), 0, 1.0)
    vase = import_ph('ceramic_vase_01', 1500)
    instance(vase, V(1.2, 4.6, .85), 0, .9)
    instance(vase, V(-5.4, 7.45, .76), 0, .8); instance(vase, V(-3.6, 7.45, .76), 1, 1.1)
    # pool side: loungers + parasols + outdoor set
    for i, x in enumerate((-4.5, -2.6, -.7)):
        fr = box('LoungerF', (.72, 2.0, .28), V(x, -8.3, .05), teak, .8)
        cu = soft('LoungerC', (.66, 1.9, .1), V(x, -8.3, .33), linen, .04)
        bk = soft('LoungerB', (.66, .7, .09), V(x, -9.1, .4), linen, .04); bk.rotation_euler = (math.radians(-35), 0, 0)
    for x in (-3.55, 2.8):
        cyl('ParaPole', .03, 2.5, V(x, -8.6, .05), teak, 8)
        cyl('ParaTop', 1.35, .38, V(x, -8.6, 2.25), linen, 18, r2=.04)
    ots = import_ph('outdoor_table_chair_set_01', 6000)
    instance(ots, V(6.0, -1.8, .05), math.radians(90))
    # garden: low stone wall, olives, pines, cypress hedge, lavender
    for (a, b, c, d) in ((-16, -1.2, -16.3, -15.8), (1.2, 16, -16.3, -15.8), (-16.3, -15.8, -16.3, 12), (15.8, 16.3, -16.3, 12)):
        poly_prism('GWall', [(a, c), (b, c), (b, d), (a, d)], 0, .9, stone, 1.5)
    ol = olive(2)
    for (x, y, s) in ((-11, -6, 1.1), (11.5, -5.5, 1.0), (-12.5, 3.5, .95), (11.5, 5.0, 1.05), (-6.5, -13.0, .9), (7.0, -12.5, .95)):
        instance(ol, V(x, y, 0), x, s)
    cy = cypress(4)
    for i in range(9):
        instance(cy, V(-14.6 + i * 3.65, 13.5, 0), i, .95)
    pn = pine(7)
    for (x, y, s) in ((-24, 6, 1.0), (22, 2, 1.1), (-30, -20, .9), (28, -24, 1.05), (0, 26, 1.15)):
        instance(pn, V(x, y, 0), x, s)
    park(ol, cy, pn)
    lavender_row('LavA', -8.5, -1.8, -9.9, 5)
    lavender_row('LavB', 1.8, 8.5, -9.9, 6)
    for x in (-9.5, 9.5):
        shrub(int(x) + 80, .7).location = V(x, -1.2, 0)
    meta = dict(
        id='villa', far=480, fog=[0xdbe3e6, 70, 260],
        sky=dict(day=[0x5f96cc, 0xe9eef0], night=[0x0b1424, 0x29324a]),
        sun=dict(dir=t3(-.45, -.75, .6), day=2.8, night=.06, color=0xfff1dc),
        hemi=dict(day=[0xdbe8f5, 0x7a6a50, 1.0], night=[0x34446a, 0x111111, .3]),
        lamps=dict(mat='Shade', day=.3, night=3.0),
        points=[dict(p=t3(-4.6, 3.6, 2.6), c=0xffcf8a, i=0, n=6, d=9), dict(p=t3(4.9, 4.6, 2.2), c=0xffcf8a, i=0, n=6, d=8),
                dict(p=t3(-1, -5.2, -.5), c=0x7fe0ff, i=0, n=5, d=9)],
        shadow=dict(size=44, center=t3(0, -1, 0)),
        eye=1.65, speed=2.8,
        walk=[[*t3(-15.4, -.4)[0::2], *t3(15.4, -15.4)[0::2]], [*t3(-6.5, 7.5)[0::2], *t3(6.5, .45)[0::2]], [*t3(-1.2, .6)[0::2], *t3(.5, -.6)[0::2]],
              [*t3(-.9, -15.0)[0::2], *t3(.9, -22)[0::2]], [*t3(-15.4, 12.6)[0::2], *t3(-7.4, -.4)[0::2]], [*t3(7.4, 12.6)[0::2], *t3(15.4, -.4)[0::2]]],
        block=dict(circles=[[*t3(x, y)[0::2], .5] for (x, y, s) in ((-11, -6, 1), (11.5, -5.5, 1), (-12.5, 3.5, 1), (11.5, 5.0, 1), (-6.5, -13.0, 1), (7.0, -12.5, 1))]
                   + [[*t3(-6.25, 5.3)[0::2], .3], [*t3(-3.55, -8.6)[0::2], .2], [*t3(2.8, -8.6)[0::2], .2], [*t3(-2.6, 2.4)[0::2], .55], [*t3(-6.3, 7.2)[0::2], .45], [*t3(2.3, .8)[0::2], .4], [*t3(-9.5, -1.2)[0::2], .7], [*t3(9.5, -1.2)[0::2], .7]],
                   rects=[[*t3(px0 - .1, py1 + .1)[0::2], *t3(px1 + .1, py0 - .1)[0::2]], [*t3(-4.95, -7.2)[0::2], *t3(-.3, -9.6)[0::2]],
                          [*t3(-6.0, 5.3)[0::2], *t3(-3.2, 4.2)[0::2]], [*t3(-6.0, 7.7)[0::2], *t3(-3.2, 7.1)[0::2]], [*t3(-6.9, 3.4)[0::2], *t3(-6.4, 1.2)[0::2]], [*t3(-5.1, 3.5)[0::2], *t3(-4.1, 2.5)[0::2]], [*t3(-.1, 5.9)[0::2], *t3(2.5, 3.4)[0::2]],
                          [*t3(3.5, 5.15)[0::2], *t3(6.3, 4.05)[0::2]], [*t3(2.8, 7.7)[0::2], *t3(6.8, 6.95)[0::2]], [*t3(5.1, -.9)[0::2], *t3(6.9, -2.7)[0::2]],
                          [*t3(-8.6, -9.7)[0::2], *t3(-1.7, -10.2)[0::2]], [*t3(1.7, -9.7)[0::2], *t3(8.6, -10.2)[0::2]]]),
        views=[
            dict(id='llegada', es='Llegada', ca='Arribada', en='Arrival', p=t3(0, -18, 0), look=t3(0, 4, 2.5)),
            dict(id='piscina', es='Piscina', ca='Piscina', en='Pool', p=t3(6.5, -9.0, 0), look=t3(-4, -4, .2)),
            dict(id='salon', es='Salón', ca='Saló', en='Living room', p=t3(-.3, 1.3, 0), look=t3(-5, 5, 1.0)),
            dict(id='cocina', es='Cocina', ca='Cuina', en='Kitchen', p=t3(2.0, 2.2, 0), look=t3(6, 6.5, 1.0)),
            dict(id='jardin', es='Jardín', ca='Jardí', en='Garden', p=t3(-13.5, -13.0, 0), look=t3(0, 2, 2.5)),
        ],
        start='llegada',
    )
    export('villa', meta)


dict(masia=masia, habitacion=habitacion, villa=villa)[WHICH]()
