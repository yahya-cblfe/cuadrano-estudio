"""Cuadrano Estudio · small Blender modelling kit for the generic 3D walkthrough concepts (own code).
Blender axes: X east, Y north, Z up. three.js (x, y, z) == Blender (x, z, -y).
Textures: CC0 Poly Haven 1k sets copied into media-src/tex (git-ignored); the compressed GLBs carry WebP copies."""
import bpy, bmesh, math, random, os, json
from mathutils import Vector, Matrix

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
TEX = ROOT + '/media-src/tex'
PH = ROOT + '/media-src/ph'
OUT = ROOT + '/media-src/glb'
os.makedirs(OUT, exist_ok=True)
_M = {}


def lin(h):
    return tuple(((h >> s & 255) / 255) ** 2.2 for s in (16, 8, 0))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _M.clear()


def _bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def tex_mat(name, tex, tint=None, rough=.85, normal=True, metal=0.0, diff=True):
    """Principled material from a Poly Haven set (diff [+ nor_gl]); optional multiply tint.
    diff=False: flat `tint` colour with only the set's normal map (fabric relief without its colour)."""
    if name in _M: return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = _bsdf(m)
    if not diff:
        b.inputs['Base Color'].default_value = (*lin(tint), 1)
    else:
        d = nt.nodes.new('ShaderNodeTexImage'); d.image = bpy.data.images.load(f'{TEX}/{tex}_diff.jpg', check_existing=True)
    if not diff:
        pass
    elif tint is not None:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        nt.links.new(d.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (*lin(tint), 1)
        nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    else:
        nt.links.new(d.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if normal:
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f'{TEX}/{tex}_nor_gl.jpg', check_existing=True)
        n.image.colorspace_settings.name = 'Non-Color'
        nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(n.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    _M[name] = m
    return m


def flat(name, color, rough=.6, metal=0, emit=None, strength=0, alpha=1.0, transmission=0):
    if name in _M: return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = _bsdf(m)
    b.inputs['Base Color'].default_value = (*lin(color), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit is not None:
        b.inputs['Emission Color'].default_value = (*lin(emit), 1); b.inputs['Emission Strength'].default_value = strength
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    if transmission: b.inputs['Transmission Weight'].default_value = transmission
    _M[name] = m
    return m


def vcol_mat(name, rough=.82):
    """Foliage etc.: base colour from the 'Col' colour attribute (exported as COLOR_0)."""
    if name in _M: return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = _bsdf(m)
    a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'
    nt.links.new(a.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    _M[name] = m
    return m


def box_uv(bm, scale=1.0, origin=Vector()):
    """World-scale box projection: `scale` metres per texture tile."""
    uv = bm.loops.layers.uv.verify(); bm.normal_update()
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co + origin
            u, v = ((c.y, c.z), (c.x, c.z), (c.x, c.y))[ax]
            if ax == 0 and n.x < 0: u = -u
            if ax == 1 and n.y > 0: u = -u
            l[uv].uv = (u / scale, v / scale)


def mesh_obj(name, bm, mat=None, uv=None, loc=(0, 0, 0), smooth=False, coll=None):
    if uv: box_uv(bm, uv, Vector(loc))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if len(me.color_attributes):
        me.color_attributes.active_color = me.color_attributes[0]
        try: me.color_attributes.render_color_index = 0
        except Exception: pass
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); o.location = loc
    (coll or bpy.context.scene.collection).objects.link(o)
    if mat:
        if isinstance(mat, (list, tuple)):
            for mm in mat: me.materials.append(mm)
        else: me.materials.append(mat)
    return o


def box(name, size, loc, mat, uv=1.0, rot=0.0, bevel=0.0):
    """Axis box: size (x, y, z), loc = centre of the bottom face. rot = Z rotation (rad)."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((0, 0, size[2] / 2)), verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', profile=.5)
    if rot: bmesh.ops.rotate(bm, cent=Vector(), matrix=Matrix.Rotation(rot, 3, 'Z'), verts=bm.verts)
    return mesh_obj(name, bm, mat, uv, loc)


def cyl(name, r, h, loc, mat, seg=16, uv=1.0, r2=None, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bmesh.ops.translate(bm, vec=Vector((0, 0, h / 2)), verts=bm.verts)
    return mesh_obj(name, bm, mat, uv, loc, smooth=smooth)


def sphere(name, r, loc, mat, sub=2, sq=(1, 1, 1), smooth=True):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    bmesh.ops.scale(bm, vec=Vector(sq), verts=bm.verts)
    return mesh_obj(name, bm, mat, None, loc, smooth=smooth)


def poly_prism(name, pts, z0, z1, mat, uv=1.0):
    """Extrude a 2D polygon (list of (x, y)) from z0 to z1."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z0)) for x, y in pts]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    top = [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=Vector((0, 0, z1 - z0)), verts=top)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_obj(name, bm, mat, uv)


def gable_wall(name, w, d, h, ridge, loc, mat, uv=2.0):
    """House body: box w (x) × d (y) × h with gable ends on the ±x sides rising to `ridge` (ridge along x? no: along y)."""
    x0, x1, y0, y1 = -w / 2, w / 2, -d / 2, d / 2
    bm = bmesh.new()
    # front/back walls are rectangles; side walls are pentagons (ridge runs along x)
    P = [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), (x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h),
         (x0, 0, ridge), (x1, 0, ridge)]
    v = [bm.verts.new(p) for p in P]
    for f in ((0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 9, 5), (3, 0, 4, 8, 7), (3, 2, 1, 0)):
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_obj(name, bm, mat, uv, loc)


def gable_roof(name, w, d, h, ridge, loc, mat, over=.45, thick=.18, uv=2.0):
    """Two roof slabs over gable_wall (ridge along x), with eaves overhang."""
    objs = []
    for s in (-1, 1):
        y_e, z_e = s * (d / 2 + over), h - over * (ridge - h) / (d / 2)
        bm = bmesh.new()
        a = [(-w / 2 - over, 0, ridge), (w / 2 + over, 0, ridge), (w / 2 + over, y_e, z_e), (-w / 2 - over, y_e, z_e)]
        vs = [bm.verts.new(p) for p in a]; f = bm.faces.new(vs)
        r = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=Vector((0, 0, thick)), verts=[e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        # UV along the slope so tiles run downhill
        uvl = bm.loops.layers.uv.verify()
        L = math.hypot(d / 2 + over, ridge - z_e)
        for fc in bm.faces:
            for l in fc.loops:
                c = l.vert.co
                t = abs(c.y) / (d / 2 + over) * L
                l[uvl].uv = (c.x / uv, t / uv)
        objs.append(mesh_obj(f'{name}{s}', bm, mat, None, loc))
    return objs


def arch_opening(name, w, h, depth, loc, mat, seg=10, rot=0.0):
    """A solid arch-topped slab (door/window leaf or dark opening), standing in the XZ plane."""
    r = w / 2; hs = h - r
    pts = [(-r, 0), (r, 0), (r, hs)] + [(r * math.cos(a), hs + r * math.sin(a)) for a in [math.pi * i / seg for i in range(1, seg)]] + [(-r, hs)]
    bm = bmesh.new(); vs = [bm.verts.new((x, 0, z)) for x, z in pts]; f = bm.faces.new(vs)
    ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=Vector((0, depth, 0)), verts=[e for e in ex['geom'] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.translate(bm, vec=Vector((0, -depth / 2, 0)), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if rot: bmesh.ops.rotate(bm, cent=Vector(), matrix=Matrix.Rotation(rot, 3, 'Z'), verts=bm.verts)
    return mesh_obj(name, bm, mat, 1.0, loc)


def tube(name, pts, radii, mat, seg=7, uv=.8):
    """Bark/branch tube along a polyline of Vector points."""
    bm = bmesh.new(); rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.orthogonal().normalized(); b = t.cross(a)
        rings.append([bm.verts.new(p + radii[i] * (math.cos(2 * math.pi * k / seg) * a + math.sin(2 * math.pi * k / seg) * b)) for k in range(seg)])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((r0[k], r0[(k + 1) % seg], r1[(k + 1) % seg], r1[k]))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_obj(name, bm, mat, uv, smooth=True)


def blob_mesh(bm, col, center, r, sq, rnd, c0, c1, sub=2, amp=.25):
    """Noise-displaced icosphere 'foliage clump' with per-vertex colour between c0 and c1."""
    g = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    vs = g['verts']
    ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    for v in vs:
        p = v.co.normalized()
        n = (math.sin(p.x * 3.1 + ph[0]) * math.sin(p.y * 2.7 + ph[1]) * math.sin(p.z * 3.3 + ph[2])
             + .5 * math.sin(p.x * 7.3 + ph[3]) * math.sin(p.y * 6.1 + ph[4]) * math.sin(p.z * 6.9 + ph[5]))
        v.co = Vector((v.co.x * sq[0], v.co.y * sq[1], v.co.z * sq[2])) * (1 + amp * n) + center
    vset = set(vs)
    for f in bm.faces:
        if f.verts[0] in vset:
            for l in f.loops:
                k = max(0, min(1, .5 + .5 * (l.vert.co.z - center.z) / (r * sq[2] + 1e-6) + rnd.uniform(-.15, .15)))
                c = [c0[i] + (c1[i] - c0[i]) * k for i in range(3)]
                l[col] = (*c, 1)


def foliage(name, clumps, c0, c1, mat, seed=1, sub=2, amp=.25):
    """clumps: list of (center Vector, radius, squash tuple)."""
    rnd = random.Random(seed); bm = bmesh.new(); col = bm.loops.layers.color.new('Col')
    a, b = lin(c0), lin(c1)
    for c, r, sq in clumps:
        blob_mesh(bm, col, c, r, sq, rnd, a, b, sub, amp)
    return mesh_obj(name, bm, mat, None, smooth=True)


def join(objs, name):
    objs = [o for o in objs if o]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name
    ca = o.data.color_attributes
    if len(ca):
        ca.active_color = ca[0]
        try: ca.render_color_index = 0
        except Exception: pass
    return o


def instance(src, loc, rz=0.0, s=1.0):
    o = bpy.data.objects.new(src.name + '_i', src.data)
    o.location = loc; o.rotation_euler = (0, 0, rz); o.scale = (s, s, s)
    bpy.context.scene.collection.objects.link(o)
    return o


def import_ph(model, max_tris=None):
    """Import a CC0 Poly Haven glTF from media-src/ph, join into one object at the origin (base at z=0)."""
    before = {o.name for o in bpy.data.objects}
    bpy.ops.import_scene.gltf(filepath=f'{PH}/{model}/{model}.gltf')
    new = [o.name for o in bpy.data.objects if o.name not in before]
    meshes = [bpy.data.objects[n] for n in new if bpy.data.objects[n].type == 'MESH']
    for o in meshes:  # bake parent transforms before joining
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.parent = None
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for n in new:
        e = bpy.data.objects.get(n)
        if e is not None and e != o: bpy.data.objects.remove(e)
    if max_tris:
        tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
        if tris > max_tris:
            m = o.modifiers.new('dec', 'DECIMATE'); m.ratio = max_tris / tris
            bpy.ops.object.modifier_apply(modifier='dec')
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    zmin = min(v.z for v in bb); cx = (min(v.x for v in bb) + max(v.x for v in bb)) / 2; cy = (min(v.y for v in bb) + max(v.y for v in bb)) / 2
    o.data.transform(Matrix.Translation((-cx, -cy, -zmin))); o.location = (0, 0, 0)
    o.name = 'PH_' + model
    # park the source far below; instances are placed with instance()
    o.location = (0, 0, -100)
    return o


def drop_source(o):
    bpy.data.objects.remove(o)


def park(*objs):
    """Hide procedural source objects (trees…) after instancing: parked below -99 m, removed at export."""
    for o in objs: o.location = (0, 0, -100)


def t3(x, y, z=0.0):
    """Blender -> three.js coordinates."""
    return [round(x, 3), round(z, 3), round(-y, 3)]


def export(name, meta):
    """Export the scene GLB + the walk metadata JSON into media-src/glb/."""
    for o in list(bpy.data.objects):
        if o.location.z <= -99: bpy.data.objects.remove(o)  # parked PH sources
    path = f'{OUT}/{name}.raw.glb'
    kw = dict(filepath=path, export_format='GLB', export_apply=True, export_yup=True, export_cameras=False,
              export_lights=False, export_extras=False)
    try:
        bpy.ops.export_scene.gltf(**kw, export_vertex_color='ACTIVE', export_all_vertex_colors=False)
    except TypeError:
        bpy.ops.export_scene.gltf(**kw)
    with open(f'{OUT}/{name}.json', 'w') as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
    print(f'EXPORTED {name}: {os.path.getsize(path) / 1e6:.2f} MB raw, ~{tris} tris (instances counted)', flush=True)
