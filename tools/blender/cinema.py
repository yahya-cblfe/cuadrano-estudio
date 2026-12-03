"""Cuadrano Estudio · Cycles 'cinema' pass for the three generic concept scenes (own work, CC0 assets only).
Builds the same scene as scenes.py (the real-time GLB source), then upgrades it for offline rendering:
scanned CC0 Poly Haven trees/shrubs instead of the low-poly web foliage, grass hair, HDRI sky + sun,
real glass and water, AgX tone mapping, depth of field. Nothing is exported; it renders stills and video frames.

  flock ~/Documents/ai-jobs/claude-team/gpu.lock nice -n 5 blender -b --factory-startup \
      -P tools/blender/cinema.py -- villa [--stills] [--video] [--test] [--only s1,v2] [--samples N]
Outputs: media-src/cine/<scene>/<shot>.png (stills) and media-src/cine/<scene>/<shot>/####.jpg (video frames).
"""
import bpy, bmesh, sys, os, math, random, re, glob, time
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
PHB = ROOT + '/media-src/phb'
HDRI = ROOT + '/media-src/hdri'
OUT = ROOT + '/media-src/cine'
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
SCENE = args[0] if args else 'villa'
TEST = '--test' in args
DO_STILLS = '--stills' in args
DO_VIDEO = '--video' in args
FILM = '--film' in args


def opt(k, d=None):
    return args[args.index(k) + 1] if k in args else d


ONLY = opt('--only'); ONLY = ONLY.split(',') if ONLY else None
sys.path.insert(0, HERE)

# ------------------------------------------------------------------ build the base scene (scenes.py, export captured)
src = open(HERE + '/scenes.py').read().rsplit('\ndict(masia=', 1)[0]
G = {'__name__': 'scenes_cine', '__file__': HERE + '/scenes.py'}
exec(compile(src, HERE + '/scenes.py', 'exec'), G)
META = {}


def _capture(name, meta):
    for o in list(bpy.data.objects):
        if o.location.z <= -99 and not o.name.startswith(('Olive', 'Cypress', 'Pine')):
            bpy.data.objects.remove(o)
    META.update(meta)


G['export'] = _capture
G[SCENE]()
scene = bpy.context.scene
lin = G['lin']


def bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def coll(name, hidden=False):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name); scene.collection.children.link(c)
        if hidden:
            bpy.context.view_layer.layer_collection.children[name].exclude = True
    return c


C_ASSETS = coll('ASSETS', hidden=True)
C_CINE = coll('CINE')

# ------------------------------------------------------------------ CC0 Poly Haven assets (append from .blend)
_assets = {}


def load_asset(aid, pick=None, lod=None):
    """Append mesh objects of a Poly Haven .blend; returns one collection per variant (filtered by regex `pick`)."""
    key = (aid, pick, lod)
    if key in _assets: return _assets[key]
    f = glob.glob(f'{PHB}/{aid}/*.blend')[0]
    with bpy.data.libraries.load(f, link=False) as (s, d):
        d.objects = s.objects
    objs = [o for o in d.objects if o is not None and o.type == 'MESH']
    keep = [o for o in objs if (pick is None or re.search(pick, o.name)) and (lod is None or re.search(f'_LOD{lod}$', o.name) or (lod == 0 and '_LOD' not in o.name))]
    for o in objs:
        if o not in keep: bpy.data.objects.remove(o)
    res = []
    for o in keep:
        c = bpy.data.collections.new(f'{aid}:{o.name}'); C_ASSETS.children.link(c); c.objects.link(o)
        o.location = (0, 0, 0); o.parent = None
        bb = [Vector(v) for v in o.bound_box]; c['h'] = max(v.z for v in bb) * o.scale.z; c['zmin'] = min(v.z for v in bb) * o.scale.z
        res.append(c)
    _assets[key] = res
    return res


def place(c, loc, rz, s, name='Veg'):
    e = bpy.data.objects.new(name, None); e.instance_type = 'COLLECTION'; e.instance_collection = c
    e.location = loc; e.rotation_euler = (0, 0, rz); e.scale = (s, s, s); C_CINE.objects.link(e)
    return e


rnd = random.Random(7)
OLIVES = load_asset('island_tree_02', r'island_tree_02_LOD1$')
OLIVES2 = load_asset('island_tree_01', r'island_tree_01_LOD1$')
PINES = load_asset('pine_tree_01', r'pine_tree_01_[abc]_LOD2$')
SHRUBS = load_asset('shrub_02', r'_LOD1$')
SEARSIA = load_asset('searsia_lucida', r'_LOD1$')
BUSH = load_asset('wild_rooibos_bush', r'_LOD1$')


# ------------------------------------------------------------------ swap the low-poly web vegetation
def swap_trees():
    n = 0
    for o in list(bpy.data.objects):
        nm = o.name
        if o.location.z <= -99:
            continue
        if nm.startswith('Olive') and o.type == 'MESH':
            c = rnd.choice(OLIVES + OLIVES2); H = 4.2 * o.scale.x * rnd.uniform(.95, 1.15)
            place(c, o.location, rnd.uniform(0, 6.28), H / c['h'], 'Olive'); n += 1
        elif nm.startswith('Pine') and o.type == 'MESH':
            c = rnd.choice(PINES); H = 11.0 * o.scale.x * rnd.uniform(.9, 1.1)
            place(c, o.location, rnd.uniform(0, 6.28), H / c['h'], 'Pine'); n += 1
        else:
            continue
        bpy.data.objects.remove(o)
    for o in list(bpy.data.objects):
        if o.location.z <= -99 and o.name.startswith(('Olive', 'Pine')):
            bpy.data.objects.remove(o)
    # procedural shrubs / pots -> scanned shrubs of the same footprint
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and re.match(r'Shrub\d+', o.name):
            r = max(o.dimensions.x, o.dimensions.y) / 2
            c = rnd.choice(SHRUBS + SEARSIA)
            w = max(Vector(v).length for v in c.objects[0].bound_box) or 1
            place(c, o.location, rnd.uniform(0, 6.28), max(.35, r * 1.5 / w * 1.4), 'Shrub')
            bpy.data.objects.remove(o)
    print('trees swapped', n, flush=True)


def leafy(m, c1, c2, scale=30, bump=.6, sss=.12):
    """Noise colour + bump + a little subsurface so foliage reads as leaves, not plastic."""
    nt = m.node_tree; b = bsdf(m); tc = nt.nodes.new('ShaderNodeTexCoord')
    n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = scale; n1.inputs['Detail'].default_value = 8; n1.inputs['Roughness'].default_value = .65
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = scale * 2.4
    nt.links.new(tc.outputs['Object'], n1.inputs['Vector']); nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*lin(c1), 1); cr.color_ramp.elements[1].color = (*lin(c2), 1)
    cr.color_ramp.elements[0].position = .3; cr.color_ramp.elements[1].position = .72
    nt.links.new(n1.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'; nt.links.new(n1.outputs['Fac'], mx.inputs[0]); nt.links.new(vo.outputs['Distance'], mx.inputs[1])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .05
    nt.links.new(mx.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = .78
    try:
        b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.1, .2, .05)
    except Exception: pass


def organic(o, strength=.12, size=.35, sub=1):
    """Break up the smooth web blobs (cypress, lavender rows, posies): subdivide + noise displacement."""
    if o.type != 'MESH': return
    t = bpy.data.textures.new(o.name + '_n', 'CLOUDS'); t.noise_scale = size; t.noise_depth = 2
    s = o.modifiers.new('sub', 'SUBSURF'); s.levels = s.render_levels = sub
    d = o.modifiers.new('disp', 'DISPLACE'); d.texture = t; d.strength = strength; d.mid_level = .5; d.texture_coords = 'GLOBAL'


def cypress_mesh():
    """Italian cypress: a narrow spindle with a rounded top, heavily noise-displaced (shared mesh)."""
    me = bpy.data.meshes.get('CypressCine')
    if me: return me
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=28, radius=1.0)
    for v in bm.verts:
        z = (v.co.z + 1) / 2                                   # 0..1
        # foliage down to the ground (blunt base, widest in the lower third), tapering to a rounded tip
        prof = min(1, z / .07) ** .5 * (1 - z) ** .5 * (1.12 - .3 * z)
        v.co.x *= .78 * prof + .04; v.co.y *= .78 * prof + .04; v.co.z = .12 + z * 7.8
    me = bpy.data.meshes.new('CypressCine'); bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    return me


def foliage_pass():
    cyp = bpy.data.materials.new('CypressLeaf'); cyp.use_nodes = True; leafy(cyp, 0x16240f, 0x3b5428, scale=26, bump=.9)
    lav = bpy.data.materials.new('LavenderLeaf'); lav.use_nodes = True; leafy(lav, 0x5b6648, 0x8a7fa8, scale=42, bump=.8)
    gen = bpy.data.materials.new('ShrubLeaf'); gen.use_nodes = True; leafy(gen, 0x2c4520, 0x6c8240, scale=40)
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.location.z <= -99: continue
        if o.data.name.startswith('Cypress') or o.name.startswith('Cypress'):
            o.data.materials.clear() if False else None
            for i, sl in enumerate(o.material_slots):
                if sl.material and sl.material.name.startswith('Foliage'): sl.material = cyp
        elif o.name.startswith(('Lav', 'BalcLav')):
            for sl in o.material_slots: sl.material = lav
            organic(o, .06, .12)
        elif o.name.startswith('Posy'):
            for sl in o.material_slots: sl.material = gen
            organic(o, .05, .08)
    # cypresses: replace the stacked web blobs with a displaced spindle + trunk
    cm = cypress_mesh(); cm.materials.append(cyp)
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.name.startswith('Cypress') and o.location.z > -99:
            n = bpy.data.objects.new('CypressC', cm); n.location = o.location; n.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
            sc = o.scale.x * rnd.uniform(.92, 1.08); n.scale = (sc * rnd.uniform(.9, 1.1), sc, sc); C_CINE.objects.link(n)
            organic(n, .32, .55, sub=2); bpy.data.objects.remove(o)
    # lavender rows -> rows of small scanned bushes
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.name.startswith(('Lav', 'BalcLav')) and o.location.z > -99:
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            x0, x1 = min(v.x for v in bb), max(v.x for v in bb); y = (min(v.y for v in bb) + max(v.y for v in bb)) / 2; z = min(v.z for v in bb)
            x = x0 + .2
            while x <= x1 - .1:
                place(rnd.choice(BUSH), (x + rnd.uniform(-.06, .06), y + rnd.uniform(-.08, .08), z), rnd.uniform(0, 6.28), rnd.uniform(1.5, 1.9), 'Lav')
                x += rnd.uniform(.32, .42)
            bpy.data.objects.remove(o)
    gr = bpy.data.materials.get('Grass')   # tint the lawn texture greener (outside the hair patch it is all you see)
    if gr:
        nt = gr.node_tree; tx = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and 'diff' in n.image.name)
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .85
        nt.links.new(tx.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (*lin(0x9fb070), 1); nt.links.new(mx.outputs[2], bsdf(gr).inputs['Base Color'])
    hl = bpy.data.materials.get('Land')
    if hl: leafy(hl, 0x3f4a2c, 0x7f7a50, scale=.08, bump=.25, sss=0)


def glass_water():
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        b = bsdf(m) if any(n.type == 'BSDF_PRINCIPLED' for n in m.node_tree.nodes) else None
        if b is None: continue
        if m.name in ('Glass',):
            b.inputs['Alpha'].default_value = 1; b.inputs['Transmission Weight'].default_value = 1; b.inputs['Roughness'].default_value = 0
            b.inputs['IOR'].default_value = 1.45; b.inputs['Base Color'].default_value = (.92, .96, .97, 1)
        if m.name == 'Water':
            b.inputs['Alpha'].default_value = 1; b.inputs['Transmission Weight'].default_value = 1; b.inputs['Roughness'].default_value = .02
            b.inputs['IOR'].default_value = 1.33; b.inputs['Base Color'].default_value = (*lin(0x7fd6e3), 1)
            nt = m.node_tree; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 4
            bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .18; nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
        if m.name == 'PoolTile':
            b.inputs['Base Color'].default_value = (*lin(0xa9dfe6), 1); b.inputs['Roughness'].default_value = .25
        if m.name in ('GlassDark',):
            b.inputs['Roughness'].default_value = .04; b.inputs['Specular IOR Level'].default_value = .8
        if m.name == 'Sea':
            b.inputs['Roughness'].default_value = .06
            nt = m.node_tree; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .6; n.inputs['Detail'].default_value = 6
            bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .25; nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])


# ------------------------------------------------------------------ grass hair on the lawns (Cycles only)
GRASS_AREAS = {   # (x0, x1, y0, y1) lawn patch, then rectangles to keep clear (paths, decks, houses, pool, courtyard)
    'masia': ((-40, 40, -50, 34), [(-14.6, 16.6, -10.6, 6.2), (-8.6, 8.6, 5.5, 16.6), (7.8, 15.2, 5.5, 14.0), (-2.2, 2.2, -60, -10)]),
    'villa': ((-16, 16, -16, 13), [(-9.2, 9.2, -9.6, .2), (-7.4, 7.4, -.2, 8.4), (-1.2, 1.2, -24, -9.3), (-16.4, 16.4, -16.4, -15.6), (-16.4, -15.6, -16.4, 12.4), (15.6, 16.4, -16.4, 12.4)]),
}


def grass():
    if SCENE not in GRASS_AREAS: return
    (x0, x1, y0, y1), clear = GRASS_AREAS[SCENE]
    step = .5; nx, ny = int((x1 - x0) / step), int((y1 - y0) / step)
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=nx, y_segments=ny, size=.5)
    for v in bm.verts: v.co.x = x0 + (v.co.x + .5) * (x1 - x0); v.co.y = y0 + (v.co.y + .5) * (y1 - y0); v.co.z = -.02
    me = bpy.data.meshes.new('GrassEmit'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('GrassEmit', me); C_CINE.objects.link(o)
    vg = o.vertex_groups.new(name='dens')
    for v in me.vertices:
        x, y = v.co.x, v.co.y
        w = 0.0 if any(a - .15 <= x <= b + .15 and c - .15 <= y <= d + .15 for a, b, c, d in clear) else 1.0
        vg.add([v.index], w, 'REPLACE')
    gm = bpy.data.materials.new('GrassBlade'); gm.use_nodes = True; nt = gm.node_tree; b = bsdf(gm)
    hi = nt.nodes.new('ShaderNodeHairInfo'); cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (*lin(0x34461c), 1); cr.color_ramp.elements[1].color = (*lin(0xa3a860), 1)
    nt.links.new(hi.outputs['Intercept'], cr.inputs['Fac'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    nt.links.new(hi.outputs['Random'], mx.inputs[0]); nt.links.new(cr.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (.75, .68, .45, 1)
    nt.links.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .6
    me.materials.append(gm)
    area = (x1 - x0) * (y1 - y0)
    ps = bpy.data.particles.new('GrassHair'); ps.type = 'HAIR'; ps.count = int(min(area * 40, 170000)); ps.hair_length = .11
    ps.child_type = 'INTERPOLATED'; ps.child_percent = 1; ps.rendered_child_count = 12; ps.child_radius = .08
    ps.roughness_1 = .015; ps.roughness_endpoint = .03; ps.child_length_threshold = .3
    ps.root_radius = 1; ps.tip_radius = 0; ps.radius_scale = .004; ps.render_step = 3; ps.display_step = 2
    ps.use_advanced_hair = True; ps.brownian_factor = .02
    o.modifiers.new('grass', 'PARTICLE_SYSTEM'); o.particle_systems[0].settings = ps
    o.particle_systems[0].vertex_group_density = 'dens'; o.particle_systems[0].vertex_group_length = 'dens'
    o.show_instancer_for_render = False
    try: scene.cycles_curves.shape = 'THICK'
    except Exception: pass
    # wildflower / dry-grass tufts scattered along wall feet and lawn edges (scanned bush, small)
    r2 = random.Random(5)
    for _ in range(70):
        x, y = r2.uniform(x0, x1), r2.uniform(y0, y1)
        if any(a - .5 <= x <= b + .5 and c - .5 <= y <= d + .5 for a, b, c, d in clear): continue
        place(r2.choice(BUSH), (x, y, -.02), r2.uniform(0, 6.28), r2.uniform(1.2, 2.2), 'Tuft')


def far_pines():
    """Scatter scanned pines on the hill ring so the horizon reads as Mediterranean woodland."""
    h = bpy.data.objects.get('Hills')
    if not h: return
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(h, dg)
    r3 = random.Random(9); n = 0
    for _ in range(420):
        a = r3.uniform(0, 6.283); r = r3.uniform(75, 140)
        p = Vector((math.cos(a) * r, math.sin(a) * r, 200))
        hit = bvh.ray_cast(h.matrix_world.inverted() @ p, Vector((0, 0, -1)))
        if hit[0] is None: continue
        loc = h.matrix_world @ hit[0]
        c = r3.choice(PINES + OLIVES); s = (r3.uniform(8, 13) if c in PINES else r3.uniform(4, 6)) / c['h']
        place(c, loc, r3.uniform(0, 6.28), s, 'FarTree'); n += 1
    print('far trees', n, flush=True)


# ------------------------------------------------------------------ world, sun, lamps
world = bpy.data.worlds.new('Sky'); world.use_nodes = True; wn = world.node_tree; scene.world = world
env = wn.nodes.new('ShaderNodeTexEnvironment'); mp = wn.nodes.new('ShaderNodeMapping'); tc = wn.nodes.new('ShaderNodeTexCoord'); bg = wn.nodes['Background']
wn.links.new(tc.outputs['Generated'], mp.inputs['Vector']); wn.links.new(mp.outputs['Vector'], env.inputs['Vector']); wn.links.new(env.outputs['Color'], bg.inputs['Color'])
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); C_CINE.objects.link(sun); sun.data.angle = math.radians(1.2)
SKY = dict(day=('kloofendal_48d_partly_cloudy_puresky', .5951), golden=('belfast_sunset_puresky', .6049))
LAMPS = []


def lamps():
    for p in META.get('points', []):
        x, y3, z3 = p['p']; loc = (x, -z3, y3)
        l = bpy.data.objects.new('Lamp', bpy.data.lights.new('Lamp', 'POINT')); l.location = loc
        l.data.color = tuple(c for c in lin(p['c'])); l.data.shadow_soft_size = .12; l['e'] = p['n'] * 40
        C_CINE.objects.link(l); LAMPS.append(l)


def light(kind, az, el, strength=1.0, sun_w=4.0, sun_col=(1, .96, .9), lamp=0.0, glow=None, exposure=0.0):
    f, u = SKY[kind]; env.image = bpy.data.images.load(f'{HDRI}/{f}.hdr', check_existing=True)
    a_hdri = 180 - (u - .5) * 360; th = math.radians(az); a_want = math.degrees(math.atan2(math.cos(th), math.sin(th)))
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(a_want - a_hdri)); bg.inputs['Strength'].default_value = strength
    d = Vector((math.sin(th) * math.cos(math.radians(el)), math.cos(th) * math.cos(math.radians(el)), math.sin(math.radians(el))))
    sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sun.data.energy = sun_w; sun.data.color = sun_col
    for l in LAMPS: l.data.energy = l['e'] * lamp; l.hide_render = lamp == 0
    if glow is not None:
        for mn in ('Bulb', 'Shade'):
            m = bpy.data.materials.get(mn)
            if m: bsdf(m).inputs['Emission Strength'].default_value = glow
    scene.view_settings.exposure = exposure


# ------------------------------------------------------------------ render setup
def use_gpu(samples):
    scene.render.engine = 'CYCLES'
    pr = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA'):
        try:
            pr.compute_device_type = t; pr.get_devices()
            if any(d.type == t for d in pr.devices): break
        except TypeError: pass
    for d in pr.devices: d.use = d.type in ('OPTIX', 'CUDA')
    scene.cycles.device = 'CPU' if '--cpu' in args else 'GPU'; c = scene.cycles
    c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .012; c.use_denoising = True
    try: c.denoiser = 'OPTIX'
    except TypeError: pass
    if FILM:   # run 6 quality: OIDN with albedo+normal guiding, tighter noise threshold, camera motion blur
        c.adaptive_threshold = float(opt('--thr', .008)); c.adaptive_min_samples = 32
        try: c.denoiser = 'OPENIMAGEDENOISE'
        except TypeError as e: print('denoiser', e)
        c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'
        try: c.denoising_quality = 'HIGH'
        except Exception: pass
        try: c.denoising_use_gpu = True
        except Exception: pass
        scene.render.use_motion_blur = True; scene.render.motion_blur_shutter = .5
        c.sample_clamp_indirect = 6.0
    c.max_bounces = 8; c.diffuse_bounces = 4; c.glossy_bounces = 4; c.transmission_bounces = 8; c.transparent_max_bounces = 16
    c.caustics_reflective = False; c.caustics_refractive = False; c.blur_glossy = 1.0
    scene.render.use_persistent_data = True
    try:
        scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'AgX - Medium High Contrast'
    except Exception as e: print('look', e)
    scene.render.resolution_x, scene.render.resolution_y = int(opt('--w', 1920)), int(opt('--h', 1080))
    scene.render.resolution_percentage = int(opt('--pct', 50 if TEST else 100))


cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); C_CINE.objects.link(cam); scene.camera = cam
cam.data.clip_start = .05; cam.data.clip_end = 3000; cam.data.sensor_width = 36


def aim(pos, tgt, lens, dof=None):
    """Two-point perspective (level camera, verticals stay vertical) via lens shift."""
    pos, tgt = Vector(pos), Vector(tgt); d = tgt - pos; dh = math.hypot(d.x, d.y)
    cam.location = pos; cam.rotation_euler = (math.radians(90), 0, math.atan2(d.y, d.x) - math.pi / 2)
    cam.data.lens = lens; cam.data.shift_y = max(-.35, min(.35, lens * d.z / (dh * 36)))
    cam.data.dof.use_dof = dof is not None
    if dof: cam.data.dof.focus_distance = (Vector(dof[0]) - pos).length; cam.data.dof.aperture_fstop = dof[1]


def game_guard():
    while os.system("pgrep -x -i 'cs2|gamescope|dota2|ShadowOfMordor.*|reaper' >/dev/null") == 0:
        print('game running - paused', flush=True); time.sleep(120)


def render_to(fn):
    os.makedirs(os.path.dirname(fn), exist_ok=True); game_guard()
    scene.render.filepath = fn; t = time.time(); bpy.ops.render.render(write_still=True)
    print(f'RENDERED {os.path.relpath(fn, ROOT)} {time.time() - t:.1f}s', flush=True)


# ------------------------------------------------------------------ shots (Blender coords: x east, y north, z up)
GOLD = dict(kind='golden', az=-70, el=11, strength=1.1, sun_w=4.5, sun_col=(1, .7, .45), lamp=.6, glow=10, exposure=.2)
DAY = dict(kind='day', az=150, el=40, strength=1.0, sun_w=4.0)
DUSK = dict(kind='golden', az=-80, el=3, strength=.55, sun_w=1.2, sun_col=(1, .55, .32), lamp=1.4, glow=26, exposure=.9)
SHOTS = {
    'masia': {
        'stills': {
            's1': ((0.0, -31.0, 1.7), (0.0, 8.0, 4.2), 32, None, GOLD),
            's2': ((13.3, 5.0, 1.55), (10.6, 12.0, 1.0), 22, None, dict(GOLD, az=-60, el=9)),
            's3': ((-10.0, -8.6, 1.5), (3.0, 5.0, 3.0), 24, None, DUSK),
        },
        'video': [
            ('v1', ((0.0, -46.0, 1.7), (0.0, -22.0, 1.7)), ((0.0, 8.0, 4.4), (0.0, 8.0, 4.0)), 30, GOLD),
            ('v2', ((-9.5, -8.0, 1.6), (-3.0, -7.5, 1.6)), ((2.0, 6.0, 3.2), (8.0, 8.0, 2.6)), 22, DUSK),
            ('v3', ((13.4, 3.8, 1.55), (13.0, 6.6, 1.55)), ((10.4, 11.5, 1.0), (10.0, 13.0, 1.0)), 20, dict(GOLD, az=-60, el=9)),
        ],
    },
    'villa': {
        'stills': {
            's1': ((5.0, -14.6, 1.45), (-2.5, -3.0, 1.5), 20, None, GOLD),
            's2': ((1.2, 0.9, 1.35), (-5.0, 5.0, 1.0), 17, None, dict(DAY, az=200, el=30, exposure=.85, lamp=.3, glow=4)),
            's3': ((-14.0, -15.0, 7.0), (0.0, 1.5, 1.2), 24, None, DAY),
        },
        'video': [
            ('v1', ((2.0, -26.0, 1.7), (1.0, -14.5, 1.7)), ((0.0, 4.0, 2.4), (-.5, 3.0, 2.0)), 24, GOLD),
            ('v2', ((10.0, -13.0, 1.5), (8.5, -10.5, 1.5)), ((-3.0, -3.0, 1.4), (-4.0, -1.5, 1.4)), 22, GOLD),
            ('v3', ((1.4, 0.7, 1.35), (0.4, 2.2, 1.35)), ((-5.0, 5.0, 1.0), (-5.6, 5.4, 1.0)), 17, dict(DAY, az=200, el=30, exposure=.85, lamp=.3, glow=4)),
        ],
    },
    'habitacion': {
        'stills': {
            's1': ((1.55, -3.0, 7.5), (-1.2, 1.6, 7.0), 18, None, dict(DAY, az=20, el=30, strength=1.3, exposure=1.0)),
            's2': ((-.3, 2.6, 7.55), (0.0, 40.0, 4.5), 22, None, dict(DAY, az=20, el=30, strength=1.3, exposure=.3)),
            's3': ((.4, -1.4, 6.95), (-2.2, .2, 6.65), 40, ((-2.3, .25, 6.62), 2.8), dict(DAY, az=20, el=30, strength=1.3, exposure=1.0)),
        },
        'video': [
            ('v1', ((1.6, -3.0, 7.5), (1.1, -1.6, 7.5)), ((-1.2, 1.6, 7.0), (-1.6, 2.4, 7.0)), 18, dict(DAY, az=20, el=30, strength=1.3, exposure=1.0)),
            ('v2', ((-.3, 2.2, 7.55), (-.3, 3.6, 7.55)), ((0.0, 40.0, 4.5), (2.0, 40.0, 4.2)), 22, dict(DAY, az=20, el=30, strength=1.3, exposure=.3)),
        ],
    },
}


def smooth(t):
    return t * t * (3 - 2 * t) * .7 + t * .3


# ------------------------------------------------------------------ run 6: film polish + keyframed 1440p30 films
TEXK = dict(Stone=1.7, Terracotta=1.5, Oak=2.2, Deck=1.4, Pavers=1.3, Gravel=1.6, RoofTiles=1.3, Plaster=1.5, Render=1.4, Wood=1.5, Bark=1.0)


def polish():
    """Cycles-only material fixes: denser texture tiling (stones/tiles/wood grain read at real size, not stretched)
    and a low-frequency colour variation so repeats don't show; slightly softer, warmer interior plaster."""
    for m in bpy.data.materials:
        k = TEXK.get(m.name)
        if not k or not m.use_nodes: continue
        nt = m.node_tree; texs = [n for n in nt.nodes if n.type == 'TEX_IMAGE']
        if not texs: continue
        uv = nt.nodes.new('ShaderNodeTexCoord'); mp_ = nt.nodes.new('ShaderNodeMapping'); mp_.inputs['Scale'].default_value = (k, k, k)
        nt.links.new(uv.outputs['UV'], mp_.inputs['Vector'])
        for t in texs: nt.links.new(mp_.outputs['Vector'], t.inputs['Vector'])
        b = bsdf(m); lk = next((l for l in nt.links if l.to_socket == b.inputs['Base Color']), None)
        if lk:   # macro variation +-8 % (object-space noise, large scale) multiplied onto the base colour
            src_ = lk.from_socket
            nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .35; nz.inputs['Detail'].default_value = 3
            nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['Object'], nz.inputs['Vector'])
            mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .9; mr.inputs['To Max'].default_value = 1.08
            nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
            nt.links.new(src_, mx.inputs[6]); nt.links.new(mr.outputs['Result'], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])


def load_whole(aid, pick=None):
    """All mesh parts of a Poly Haven .blend in ONE collection (frame + glass, pot + plant), real-world scale."""
    key = ('whole', aid, pick)
    if key in _assets: return _assets[key]
    f = glob.glob(f'{PHB}/{aid}/*.blend')[0]
    with bpy.data.libraries.load(f, link=False) as (s_, d):
        d.objects = s_.objects
    c = bpy.data.collections.new(f'{aid}:whole'); C_ASSETS.children.link(c)
    zs = []; xs = []; ys = []
    for o in d.objects:
        if o is None: continue
        if o.type != 'MESH' or (pick and not re.search(pick, o.name)): bpy.data.objects.remove(o); continue
        c.objects.link(o); W_ = [o.matrix_basis @ Vector(v) for v in o.bound_box]
        zs += [v.z for v in W_]; xs += [v.x for v in W_]; ys += [v.y for v in W_]
    c.instance_offset = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, 0)   # variants sit side by side: centre this one
    c['h'] = max(zs) - min(zs); c['zmin'] = min(zs); _assets[key] = c
    return c


def dress():
    """Fill the bare masia porch: CC0 lanterns (with a warm candle light) down the long table, tall plants in the corners."""
    if SCENE != 'masia': return
    lan = load_whole('Lantern_01'); pot = load_whole('pachira_aquatica_01', r'_d$')
    for y in (8.0, 9.75, 11.5):
        s_ = .3 / lan['h']; place(lan, (11.2, y, .805 - lan['zmin'] * s_), rnd.uniform(0, 6.28), s_, 'Lantern')
        l = bpy.data.objects.new('Candle', bpy.data.lights.new('Candle', 'POINT')); l.location = (11.2, y, .93)
        l.data.color = lin(0xffb46b); l.data.shadow_soft_size = .03; l['e'] = 6; C_CINE.objects.link(l); LAMPS.append(l)
    for x, y in ((9.4, 12.9), (13.0, 12.9), (14.0, 7.0)):
        s_ = 1.5 / pot['h']; place(pot, (x, y, .02 - pot['zmin'] * s_), rnd.uniform(0, 6.28), s_, 'Pot')


def _orbit(c, r, h, a0, a1, n=7):
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / (n - 1))), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / (n - 1))), h) for i in range(n)]


# afternoon sun under a blue, partly cloudy sky: warm key light, crisp shadows, no grey overcast look
WARM = dict(kind='day', az=-65, el=16, strength=.85, sun_w=5.0, sun_col=(1, .8, .58), lamp=.4, glow=6, exposure=.15)
EVE = dict(kind='golden', az=-75, el=6, strength=.8, sun_w=3.2, sun_col=(1, .62, .38), lamp=1.2, glow=22, exposure=.55)
MAS = dict(kind='day', az=-72, el=9, strength=.7, sun_w=4.5, sun_col=(1, .68, .42), lamp=.9, glow=14, exposure=.35)
INT = dict(kind='day', az=200, el=24, strength=1.2, sun_w=5.0, sun_col=(1, .9, .78), exposure=.75, lamp=.25, glow=4)
# (shot, seconds, camera path points, target path points, lens, light); paths are smooth Bezier curves
FILMS = {
    'villa': [
        ('f1', 5.5, [(2.0, -27.0, 1.7), (1.4, -20.0, 1.7), (1.0, -14.0, 1.65)], [(0.0, 4.0, 2.6), (0.0, 3.5, 2.3), (-.5, 3.0, 2.0)], 24, WARM),
        ('f2', 4.5, [(10.5, -13.5, 1.5), (9.6, -11.8, 1.5), (8.4, -10.2, 1.5)], [(-3.0, -3.0, 1.4), (-3.5, -2.2, 1.4), (-4.2, -1.4, 1.4)], 22, WARM),
        ('f3', 4.5, [(-11.5, -10.5, 1.25), (-10.0, -12.0, 1.25), (-8.0, -12.8, 1.25)], [(-1.0, 2.0, 1.6), (0.0, 2.0, 1.6), (1.0, 2.2, 1.6)], 20, WARM),
        ('f4', 5.5, _orbit((0.0, 0.0), 21.0, 8.0, -140, -75), [(0.0, 1.0, 1.2)] * 3, 26, WARM),
    ],
    'masia': [
        ('f1', 4.5, _orbit((1.0, 6.0), 30.0, 11.0, -120, -70), [(1.0, 7.0, 3.0)] * 3, 28, MAS),
        ('f2', 4.5, [(-9.5, -8.0, 1.6), (-6.2, -8.2, 1.6), (-3.0, -7.5, 1.6)], [(2.0, 6.0, 3.2), (5.0, 7.0, 2.9), (8.0, 8.0, 2.6)], 22, MAS),
        ('f3', 4.0, [(13.4, 3.8, 1.55), (13.2, 5.2, 1.55), (13.0, 6.6, 1.55)], [(10.6, 11.0, .85), (10.4, 11.8, .85), (10.2, 12.6, .85)], 24, MAS),
    ],
}


def _path(pts, t):
    """De Casteljau Bezier through the control points (smooth, no kinks)."""
    P = [Vector(p) for p in pts]
    while len(P) > 1:
        P = [P[i].lerp(P[i + 1], t) for i in range(len(P) - 1)]
    return P[0]


def _ease(t):
    s = t * t * t * (t * (6 * t - 15) + 10)       # smootherstep: zero velocity + acceleration at both ends
    return .7 * s + .3 * t                          # keep a little drift so the crossfades never sit on a dead stop


def film():
    fps = int(opt('--fps', 30)); scene.render.fps = fps; ext = opt('--ext', 'png')
    W = int(opt('--w', 2560)); tag = opt('--tag', f'{W}')
    for k, secs, P, T, lens, L in FILMS[SCENE]:
        if ONLY and k not in ONLY: continue
        light(**L); n = int(round(secs * fps))
        cam.animation_data_clear(); cam.data.animation_data_clear()
        for f in range(-1, n + 1):          # one key per frame (plus one either side for the motion-blur shutter)
            t = _ease(min(1, max(0, f / (n - 1))))
            aim(_path(P, t), _path(T, t), lens)
            for prop in ('location', 'rotation_euler'): cam.keyframe_insert(prop, frame=f + 1)
            cam.data.keyframe_insert('lens', frame=f + 1); cam.data.keyframe_insert('shift_y', frame=f + 1)
        frames = [n // 2] if TEST else list(range(n))
        if opt('--frames'):
            a_, b_ = map(int, opt('--frames').split('-')); frames = [f for f in frames if a_ <= f <= b_]
        for f in frames:
            fn = f'{OUT}6/{SCENE}/{"test_" if TEST else ""}{k}/{f:04d}.{ext}'
            if os.path.exists(fn) and not TEST: continue
            scene.frame_set(f + 1)
            if ext == 'png':
                scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_depth = '8'; scene.render.image_settings.compression = 15
            else:
                scene.render.image_settings.file_format = 'JPEG'; scene.render.image_settings.quality = 96
            render_to(fn)


def main():
    use_gpu(int(opt('--samples', 384 if DO_STILLS and not DO_VIDEO else 48)))
    swap_trees(); foliage_pass(); glass_water(); grass(); far_pines(); lamps()
    if FILM:
        polish(); dress(); film(); print('CINE DONE', SCENE, flush=True); return
    S = SHOTS[SCENE]
    if DO_STILLS:
        scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_depth = '8'
        for k, (p, t, lens, dof, L) in S['stills'].items():
            if ONLY and k not in ONLY: continue
            light(**L); aim(p, t, lens, dof)
            render_to(f'{OUT}/{SCENE}/{"test_" if TEST else ""}{k}.png')
    if DO_VIDEO:
        n = int(opt('--n', 192)); fr = opt('--frames')
        a_, b_ = map(int, fr.split('-')) if fr else (0, n - 1)
        for k, P, T, lens, L in S['video']:
            if ONLY and k not in ONLY: continue
            light(**L)
            frames = [n // 2] if TEST else range(a_, b_ + 1)
            for f in frames:
                fn = f'{OUT}/{SCENE}/{"test_" if TEST else ""}{k}/{f:04d}.jpg'
                if os.path.exists(fn) and not TEST: continue
                t = smooth(f / (n - 1))
                aim(Vector(P[0]).lerp(Vector(P[1]), t), Vector(T[0]).lerp(Vector(T[1]), t), lens)
                scene.render.image_settings.file_format = 'JPEG'; scene.render.image_settings.quality = 94
                render_to(fn)
    if '--save' in args:
        bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{SCENE}.blend')
    print('CINE DONE', SCENE, flush=True)


main()
