"""Kit d'assets low poly « Signal Perdu » : généré avec Blender (bpy).
Usage : blender --background --python Tools/kit.py -- <dossier_sortie>
Unités : 1 unité Blender = 1 cm (= 1 unité Unreal). Flat shading, bevels 1 segment.
Les noms de matériaux Blender (Concrete, Metal, Glow_Blue...) sont remappés sur les MI_* d'Unreal à l'import.
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix, Euler

OUT = sys.argv[sys.argv.index('--') + 1]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
us = bpy.context.scene.unit_settings
us.system = 'METRIC'; us.scale_length = 0.01; us.length_unit = 'CENTIMETERS'
MATS = {}
def getmat(n):
    if n not in MATS: MATS[n] = bpy.data.materials.new(n)
    return MATS[n]


class M:
    def __init__(s, name):
        s.name = name; s.bm = bmesh.new(); s.slots = []

    def mi(s, mat):
        if mat not in s.slots: s.slots.append(mat)
        return s.slots.index(mat)

    def _xf(s, verts, c, rot=(0, 0, 0), scale=(1, 1, 1)):
        mt = Matrix.Translation(Vector(c)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal(Vector((*scale, 1)))
        bmesh.ops.transform(s.bm, matrix=mt, verts=verts)

    def _paint(s, verts, mat):
        mi = s.mi(mat)
        for f in {f for v in verts for f in v.link_faces}: f.material_index = mi

    def box(s, c, sz, mat, bevel=1.2, rot=(0, 0, 0)):
        g = bmesh.ops.create_cube(s.bm, size=1.0)['verts']
        s._xf(g, c, rot, sz); s._paint(g, mat)
        b = min(bevel, min(sz) * 0.4)
        if b > 0.2:
            bmesh.ops.bevel(s.bm, geom=list({e for v in g for e in v.link_edges}), offset=b, segments=1, affect='EDGES')

    def cyl(s, c, r, h, mat, seg=8, r2=None, axis='Z', bevel=0, rz=0):
        g = bmesh.ops.create_cone(s.bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=(r if r2 is None else r2), depth=h)['verts']
        rim = [e for e in {e for v in g for e in v.link_edges} if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4]
        s._xf(g, c, {'Z': (0, 0, rz), 'X': (0, 90, rz), 'Y': (90, 0, rz)}[axis]); s._paint(g, mat)
        if bevel > 0.2: bmesh.ops.bevel(s.bm, geom=rim, offset=bevel, segments=1, affect='EDGES')

    def prism(s, pts, plane, d0, d1, mat):
        P = lambda a, b, d: {'XZ': (a, d, b), 'YZ': (d, a, b), 'XY': (a, b, d)}[plane]
        f0 = [s.bm.verts.new(P(a, b, d0)) for a, b in pts]; f1 = [s.bm.verts.new(P(a, b, d1)) for a, b in pts]
        n = len(pts); faces = [s.bm.faces.new(f0), s.bm.faces.new(f1[::-1])]
        for i in range(n): faces.append(s.bm.faces.new([f0[i], f0[(i + 1) % n], f1[(i + 1) % n], f1[i]]))
        mi = s.mi(mat)
        for f in faces: f.material_index = mi
        bmesh.ops.recalc_face_normals(s.bm, faces=faces)

    def bipyr(s, c, r, ht, hb, seg, mat, rz=0):
        c = Vector(c)
        ring = [s.bm.verts.new((c.x + r * math.cos(math.radians(rz) + 2 * math.pi * k / seg), c.y + r * math.sin(math.radians(rz) + 2 * math.pi * k / seg), c.z)) for k in range(seg)]
        top = s.bm.verts.new((c.x, c.y, c.z + ht)); bot = s.bm.verts.new((c.x, c.y, c.z - hb)); faces = []
        for k in range(seg):
            a, b = ring[k], ring[(k + 1) % seg]
            faces.append(s.bm.faces.new([a, b, top])); faces.append(s.bm.faces.new([b, a, bot]))
        mi = s.mi(mat)
        for f in faces: f.material_index = mi
        bmesh.ops.recalc_face_normals(s.bm, faces=faces)

    def tube(s, pts, r, mat, seg=6, cap=True):
        pts = [Vector(p) for p in pts]; rings = []; n = None
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if n is None:
                ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0)); n = (ref - t * ref.dot(t)).normalized()
            else: n = (n - t * n.dot(t)).normalized()
            b = t.cross(n)
            rings.append([s.bm.verts.new(p + (n * math.cos(2 * math.pi * k / seg) + b * math.sin(2 * math.pi * k / seg)) * r) for k in range(seg)])
        faces = []
        for i in range(len(rings) - 1):
            for k in range(seg): faces.append(s.bm.faces.new([rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]]))
        if cap: faces.append(s.bm.faces.new(rings[0][::-1])); faces.append(s.bm.faces.new(rings[-1]))
        mi = s.mi(mat)
        for f in faces: f.material_index = mi
        bmesh.ops.recalc_face_normals(s.bm, faces=faces)

    def export(s):
        bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts[:], dist=0.0005) if False else None
        uvl = s.bm.loops.layers.uv.new('UVMap')
        for f in s.bm.faces:
            n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
            for l in f.loops:
                c = l.vert.co; u, v = [(c.y, c.z), (c.x, c.z), (c.x, c.y)][ax]
                l[uvl].uv = (u / 100.0, v / 100.0)
        me = bpy.data.meshes.new(s.name); s.bm.to_mesh(me); s.bm.free()
        for sl in s.slots: me.materials.append(getmat(sl))
        for p in me.polygons: p.use_smooth = False
        ob = bpy.data.objects.new(s.name, me); bpy.context.scene.collection.objects.link(ob)
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, s.name + '.fbx'), use_selection=True, object_types={'MESH'},
                                 apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0,
                                 mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False)
        print("EXPORTED", s.name, len(me.polygons), "faces", s.slots)


def asset(name):
    def deco(fn):
        m = M(name); fn(m); m.export()
        return fn
    return deco


def hazard(m, x0, x1, z0, z1, y0, y1, n=8, plane='XZ'):
    """bandes diagonales jaune/noir (plan XZ, extrudé en Y)."""
    w = (x1 - x0) / n; h = z1 - z0
    for i in range(n):
        xa = x0 + i * w
        pts = [(xa, z0), (xa + w * 0.5, z0), (min(xa + w * 0.5 + h * 0.5, x1), z1), (min(xa + h * 0.5, x1), z1)]
        if pts[2][0] > pts[0][0] + 0.5 and xa + w * 0.5 <= x1: m.prism(pts, 'XZ', y0, y1, 'Black')


# ====================================================================== ARCHITECTURE
for H in (500, 700, 900):
    for var in ('A', 'B'):
        @asset(f'SM_WallDress_{var}_{H}')
        def _(m, H=H, var=var):
            W = 200
            m.box((0, 7, 15), (W, 14, 30), 'Metal', 1.5)
            m.box((0, 4, 90), (W, 8, 120), 'ConcreteDark', 1)
            for z in (34, 146): m.box((0, 7, z), (W - 8, 14, 8), 'Metal', 1.2)
            for x in (-96, 0, 96): m.box((x, 7, 90), (8, 14, 112), 'Metal', 1.2)
            for x in (-48, 48): m.box((x, 9.5, 90), (76, 3, 100), 'Concrete', 0.8)
            for x in (-96, 0, 96):
                for z in (34, 146): m.cyl((x, 15, z), 2.6, 2.5, 'Metal', 6, axis='Y')
            m.box((0, 5, 160), (W, 10, 20), 'Yellow', 0.8); hazard(m, -100, 100, 150, 170, 10, 11.5, 10)
            if var == 'A':
                m.box((0, 6, 310), (120, 12, 160), 'Black', 1)
                for z in range(250, 372, 24): m.box((0, 13, z), (116, 5, 10), 'Metal', 1)
                for z in (226, 394): m.box((0, 7, z), (136, 14, 8), 'Metal', 1.2)
                for x in (-64, 64): m.box((x, 7, 310), (8, 14, 176), 'Metal', 1.2)
            else:
                m.cyl((0, 22, 205), 9, W, 'Rust', 8, axis='X'); m.cyl((0, 22, 240), 7, W, 'Metal', 8, axis='X')
                for x in (-60, 60): m.box((x, 11, 222), (6, 22, 62), 'Metal', 1)
                for x in (-92, 92):
                    m.cyl((x, 22, 205), 12, 5, 'Metal', 8, axis='X', bevel=1); m.cyl((x, 22, 240), 10, 5, 'Metal', 8, axis='X', bevel=1)
                m.cyl((0, 32, 290), 14, 8, 'Black', 10, axis='Y', bevel=1); m.cyl((0, 36.5, 290), 10, 2, 'Glow_Yellow', 10, axis='Y')
                m.box((0, 7, 330), (70, 14, 30), 'Metal', 1.2); m.box((0, 14.5, 330), (54, 2, 14), 'Glow_Red', 0.5)
            m.box((0, 10, H - 8), (W, 20, 16), 'Metal', 1.5); m.box((0, 6, H - 22), (W, 12, 12), 'Rust', 1)
            for x in (-90, -30, 30, 90): m.cyl((x, 20.5, H - 8), 2.5, 2, 'Metal', 6, axis='Y')

    @asset(f'SM_Pilaster_{H}')
    def _(m, H=H):
        m.box((0, 12, 15), (46, 24, 30), 'Metal', 2); m.box((0, 10, 30 + (H - 70) / 2), (36, 20, H - 70), 'Concrete', 1.5)
        m.box((0, 12, H - 20), (46, 24, 40), 'Metal', 2); m.box((0, 10.5, 80), (38, 21, 100), 'Yellow', 1)
        for z in (30, 64, 98): m.prism([(-19, z), (-19, z + 16), (19, z + 34), (19, z + 18)], 'XZ', 21, 22.5, 'Black')
        m.box((0, 23, H - 40), (40, 3, 8), 'Glow_Red', 0.5)

for W, H in ((600, 400), (600, 500), (200, 260)):
    @asset(f'SM_Portal_{W}x{H}')
    def _(m, W=W, H=H):
        for sx in (-1, 1):
            x = sx * (W / 2 + 15)
            m.box((x, 0, H / 2), (30, 64, H), 'ConcreteDark', 2)
            m.box((x - sx * 12, 0, H / 2), (6, 70, H), 'Metal', 1.2)
            m.box((x, 0, 55), (31, 65, 110), 'Yellow', 1)
            for sy in (-1, 1):
                for z in (0, 36, 72): m.prism([(x - 15, z), (x - 15, z + 18), (x + 15, z + 54), (x + 15, z + 36)], 'XZ', sy * 32.2, sy * 33.7, 'Black')
        m.box((0, 0, H + 17), (W + 60, 64, 34), 'Metal', 2); m.box((0, 0, H + 4), (W, 70, 8), 'Rust', 1)
        for sy in (-1, 1): m.box((0, sy * 33, H + 17), (W - 40, 3, 7), 'Glow_Yellow', 0.5)

@asset('SM_Pillar_Hex_700')
def _(m):
    H = 700
    m.cyl((0, 0, 20), 72, 40, 'ConcreteDark', 6, bevel=3); m.cyl((0, 0, H / 2), 52, H - 90, 'Concrete', 6)
    m.cyl((0, 0, H - 25), 68, 50, 'Metal', 6, bevel=3); m.cyl((0, 0, 150), 54, 100, 'Yellow', 6)
    for z in (120, 150, 180): m.cyl((0, 0, z), 55, 14, 'Black', 6)
    m.cyl((0, 0, 330), 56, 8, 'Glow_Red', 6); m.cyl((0, 0, 560), 56, 8, 'Glow_Red', 6)

for L in (600, 920, 1000, 1100):
    @asset(f'SM_Beam_{L}')
    def _(m, L=L):
        m.box((0, 0, -3), (40, L, 6), 'Metal', 1.2); m.box((0, 0, -43), (40, L, 6), 'Metal', 1.2); m.box((0, 0, -23), (6, L, 34), 'Metal', 0.8)
        for y in range(-L // 2 + 50, L // 2, 100):
            m.box((0, y, -23), (14, 4, 34), 'Rust', 0.6)
            for x in (-12, 12): m.cyl((x, y, 0.5), 2.5, 2, 'Metal', 6)

@asset('SM_LightStrip_200')
def _(m):
    m.box((0, 0, -3), (200, 36, 6), 'Metal', 1.5); m.box((0, 0, -6.5), (188, 24, 3), 'Glow_White', 0.5)

@asset('SM_Lamp_Caged')
def _(m):
    m.box((0, 3, 0), (30, 6, 30), 'Metal', 1.5); m.box((0, 14, 0), (7, 16, 7), 'Metal', 1)
    m.cyl((0, 28, 0), 9, 24, 'Glow_White', 8); m.cyl((0, 28, 13), 13, 3, 'Metal', 8); m.cyl((0, 28, -13), 13, 3, 'Metal', 8)
    for a in range(4):
        x = 12 * math.cos(math.pi / 2 * a + math.pi / 4); y = 12 * math.sin(math.pi / 2 * a + math.pi / 4)
        m.box((x, 28 + y, 0), (2.5, 2.5, 26), 'Black', 0.4)

@asset('SM_Lamp_Hanging')
def _(m):
    m.box((0, 0, -22), (3, 3, 44), 'Black', 0.5); m.cyl((0, 0, -1), 10, 4, 'Metal', 8)
    m.cyl((0, 0, -58), 36, 28, 'Metal', 10, r2=8, bevel=1.5); m.cyl((0, 0, -76), 14, 12, 'Glow_White', 8); m.cyl((0, 0, -46), 9, 6, 'Black', 8)

@asset('SM_Gem')
def _(m): m.bipyr((0, 0, 0), 50, 80, 80, 6, 'Glow_Blue', 30)

@asset('SM_BeaconGem')
def _(m): m.bipyr((0, 0, 0), 90, 130, 130, 6, 'Glow_Blue', 30)

@asset('SM_BeaconPillar')
def _(m):
    m.cyl((0, 0, 150), 24, 300, 'Metal', 8, r2=13, bevel=1.2)
    for z in (40, 120, 200): m.cyl((0, 0, z), 28, 10, 'ConcreteDark', 8, bevel=2)
    m.cyl((0, 0, 296), 38, 12, 'Metal', 8, bevel=2)
    for a in range(4):
        x = 30 * math.cos(math.pi / 2 * a); y = 30 * math.sin(math.pi / 2 * a)
        m.box((x, y, 318), (7, 7, 36), 'Metal', 1, rot=(-math.degrees(math.sin(math.pi / 2 * a)) * 0.18, math.degrees(math.cos(math.pi / 2 * a)) * 0.18, 0))

@asset('SM_BeaconFoot')
def _(m):
    m.cyl((0, 0, 10), 110, 20, 'ConcreteDark', 8, bevel=3); m.cyl((0, 0, 22), 88, 6, 'Metal', 8, bevel=1.5)
    for a in range(8): m.cyl((80 * math.cos(math.pi / 4 * a), 80 * math.sin(math.pi / 4 * a), 27), 5, 6, 'Metal', 6)

@asset('SM_EmitterPedestal')
def _(m):
    m.cyl((0, 0, 7), 56, 14, 'ConcreteDark', 8, bevel=2.5); m.cyl((0, 0, 50), 40, 72, 'Metal', 8, r2=34, bevel=1.5)
    m.cyl((0, 0, 30), 44, 8, 'Rust', 8, bevel=1.5); m.cyl((0, 0, 70), 42, 6, 'Rust', 8, bevel=1.5)
    m.cyl((0, 0, 94), 50, 12, 'Metal', 8, bevel=2); m.cyl((0, 0, 60), 22, 2, 'Glow_White', 8, axis='Z')

@asset('SM_EmitterCup')
def _(m):
    m.cyl((0, 0, 3), 48, 6, 'ConcreteDark', 8, bevel=1.5)
    for a in range(4):
        x = 40 * math.cos(math.pi / 2 * a + 0.78); y = 40 * math.sin(math.pi / 2 * a + 0.78)
        m.box((x, y, 28), (6, 6, 56), 'Metal', 1, rot=(-math.degrees(math.sin(math.pi / 2 * a + 0.78)) * 0.22, math.degrees(math.cos(math.pi / 2 * a + 0.78)) * 0.22, 0))

@asset('SM_DoorPillar')
def _(m):
    H = 700
    m.box((0, 0, H / 2), (110, 190, H), 'ConcreteDark', 3); m.box((0, 0, 15), (120, 200, 30), 'Metal', 2); m.box((0, 0, H - 15), (120, 200, 30), 'Metal', 2)
    m.box((-56, 0, 100), (4, 192, 120), 'Yellow', 1)
    for sz in (40, 80, 120):
        m.prism([(-96, 40 + sz - 40 + 0), (-96, 58 + sz - 40), (96, 98 + sz - 40 - 20), (96, 80 + sz - 40 - 20)], 'YZ', -59, -57.5, 'Black') if False else None
    for z in (40, 72, 104, 136): m.prism([(-96, z), (-96, z + 14), (96, z + 14 + 20), (96, z + 20)], 'YZ', -59, -57, 'Black')
    for y in (-60, 60): m.box((-57, y, 400), (4, 14, 400), 'Metal', 1)
    m.box((-57, 0, 640), (4, 150, 12), 'Glow_Green', 0.5)

@asset('SM_DoorLintel')
def _(m):
    m.box((0, 0, 0), (120, 1000, 100), 'ConcreteDark', 3); m.box((0, 0, 44), (124, 1004, 12), 'Metal', 2); m.box((0, 0, -44), (124, 1004, 12), 'Metal', 2)
    m.box((-61, 0, 0), (3, 760, 14), 'Glow_Green', 0.5)
    for y in range(-450, 451, 100): m.cyl((-62, y, 38), 4, 3, 'Metal', 6, axis='X')

@asset('SM_DoorPanel')
def _(m):
    m.box((0, 0, 0), (40, 600, 600), 'Door', 3)
    m.box((-21, 0, 288), (4, 600, 24), 'Metal', 1.2); m.box((-21, 0, -288), (4, 600, 24), 'Metal', 1.2)
    m.box((-21, 288, 0), (4, 24, 600), 'Metal', 1.2); m.box((-21, -288, 0), (4, 24, 600), 'Metal', 1.2)
    for y in range(-260, 261, 65):
        for z in (288, -288): m.cyl((-24, y, z), 5, 3, 'Black', 6, axis='X')

# ====================================================================== PROPS
for s, nm in ((60, 'Crate_60'), (100, 'Crate_100'), (150, 'Crate_150')):
    @asset(f'SM_{nm}')
    def _(m, s=s):
        h = s / 2; p = 0.14 * s
        m.box((0, 0, h), (s, s, s), 'Crate', 2)
        for sx in (-1, 1):
            for sy in (-1, 1): m.box((sx * (h - p / 2), sy * (h - p / 2), h), (p + 3, p + 3, s + 2), 'Metal', 1.5)
        for z in (0.07 * s, s - 0.07 * s): m.box((0, 0, z), (s + 3, s + 3, 0.1 * s), 'Rust', 1.2)
        for sg in (-1, 1):
            for ang in (45, -45):
                m.box((0, sg * (h + 1.5), h), (0.09 * s, 3, 1.15 * s), 'Metal', 1, rot=(0, ang, 0))
                m.box((sg * (h + 1.5), 0, h), (3, 0.09 * s, 1.15 * s), 'Metal', 1, rot=(ang, 0, 0))

for nm, body in (('Rust', 'Rust'), ('Red', 'RedPaint'), ('Hazard', 'Yellow')):
    @asset(f'SM_Barrel_{nm}')
    def _(m, body=body):
        m.cyl((0, 0, 45), 28, 88, body, 10, bevel=2)
        for z in (10, 45, 80): m.cyl((0, 0, z), 31, 5, 'Metal', 10, bevel=1)
        m.cyl((0, 0, 90), 24, 3, 'Metal', 10, bevel=1); m.cyl((12, 6, 92), 4, 4, 'Black', 6)
        if body == 'Yellow':
            for z in (28, 62): m.cyl((0, 0, z), 29, 10, 'Black', 10)

for nm, col in (('Teal', 'Teal'), ('Orange', 'Orange')):
    @asset(f'SM_Container_{nm}')
    def _(m, col=col):
        L, W, H = 600, 240, 260
        m.box((0, 0, 130), (L - 20, W - 8, H - 24), col, 2)
        for z in (6, H - 6): m.box((0, 0, z), (L, W, 12), 'Metal', 2)
        for sx in (-1, 1):
            for sy in (-1, 1): m.box((sx * (L / 2 - 8), sy * (W / 2 - 8), 130), (16, 16, H), 'Metal', 2)
        for x in range(-270, 271, 30):
            for sy in (-1, 1): m.box((x, sy * (W / 2 - 3), 130), (14, 5, 200), col, 0.8)
        for sy in (-1, 1):
            for x in (-250, 0, 250): m.box((x, sy * (W / 2 + 1), 20), (60, 3, 14), 'Black', 0.6)
        for y in (-80, -26, 26, 80):
            m.box((L / 2 + 2, y, 130), (4, 8, 220), 'Metal', 1)
        m.box((L / 2 + 3, 0, 130), (3, 4, 220), 'Black', 0.5)
        for y in (-52, 52): m.box((L / 2 + 5, y, 120), (5, 14, 5), 'Metal', 0.8)

@asset('SM_JerseyBarrier')
def _(m):
    m.prism([(-30, 0), (30, 0), (30, 22), (11, 100), (-11, 100), (-30, 22)], 'YZ', -100, 100, 'Concrete')
    for x in (-60, 0, 60): m.box((x, 0, 99), (28, 18, 3), 'Yellow', 0.6)
    for sx in (-1, 1): m.box((sx * 99, 0, 6), (2, 60, 8), 'Black', 0.5)

@asset('SM_Terminal')
def _(m):
    m.box((0, 0, 45), (90, 60, 90), 'Metal', 2); m.box((0, -2, 100), (84, 36, 6), 'Black', 1)
    m.box((0, 10, 118), (80, 6, 56), 'Metal', 1.5, rot=(-12, 0, 0)); m.box((0, 13.5, 118), (70, 2, 46), 'Glow_Neon', 0.5, rot=(-12, 0, 0))
    m.box((0, -22, 94), (70, 20, 4), 'ConcreteDark', 1, rot=(-10, 0, 0))
    for x, g in ((-30, 'Glow_Red'), (-18, 'Glow_Yellow'), (-6, 'Glow_Green')): m.box((x, -29, 66), (8, 3, 8), g, 0.5)
    for z in (20, 34): m.box((20, -30.5, z), (40, 2, 6), 'Black', 0.5)

@asset('SM_Generator')
def _(m):
    m.box((0, 0, 70), (200, 100, 120), 'Rust', 2.5); m.box((0, 0, 8), (210, 110, 16), 'Metal', 2)
    m.cyl((-40, -52, 70), 38, 6, 'Black', 10, axis='Y');
    for a in range(3): m.box((-40, -56, 70), (70, 3, 8), 'Metal', 0.6, rot=(0, a * 60, 0))
    m.box((55, -51, 90), (70, 4, 50), 'Metal', 1); m.cyl((55, -54, 100), 10, 4, 'Glow_Yellow', 8, axis='Y'); m.cyl((80, -54, 100), 10, 4, 'Glow_Red', 8, axis='Y')
    m.box((55, -50, 52), (70, 3, 18), 'Yellow', 0.6)
    m.cyl((70, 20, 150), 12, 60, 'Metal', 8, bevel=1.5); m.cyl((70, 20, 184), 16, 6, 'Black', 8)
    for x in (-60, 0, 60): m.box((x, 30, 131), (40, 24, 4), 'Metal', 0.8)

@asset('SM_Locker')
def _(m):
    m.box((0, 0, 95), (60, 50, 190), 'Metal', 1.5)
    for sy in (-1, 1): pass
    for x in (-15, 15):
        m.box((x, -25.5, 100), (26, 2, 170), 'Door', 0.8)
        for z in range(140, 170, 8): m.box((x, -26.8, z), (18, 1.5, 3), 'Black', 0.4)
        m.box((x + (8 if x < 0 else -8), -27.5, 95), (3, 3, 16), 'Black', 0.5)

@asset('SM_Shelf')
def _(m):
    for sx in (-1, 1):
        for sy in (-1, 1): m.box((sx * 88, sy * 23, 100), (5, 5, 200), 'Metal', 1)
    for z in (6, 70, 134, 196): m.box((0, 0, z), (180, 50, 5), 'Rust', 1)
    for x, z, s in ((-55, 70, 50), (10, 70, 36), (55, 134, 45), (-40, 134, 38)): m.box((x, 0, z + 2.5 + s / 2), (s, 36, s), 'Crate', 1.5)
    m.box((-20, 0, 6 + 2.5 + 20), (60, 38, 40), 'Crate', 1.5)

@asset('SM_Cable_Swag_400')
def _(m):
    pts = [(x, 0, -45 * math.sin(math.pi * (x + 200) / 400)) for x in range(-200, 201, 25)]
    m.tube(pts, 2.6, 'Black', 5)
    for x in (-200, 200): m.box((x, 0, 3), (8, 8, 14), 'Metal', 1)

# ====================================================================== SOL
@asset('SM_Floor_Grate_200')
def _(m):
    m.box((0, 0, 1), (200, 200, 2), 'Black', 0.5)
    for x in range(-90, 91, 20): m.box((x, 0, 2.5), (6, 196, 3), 'Metal', 0.5)
    m.box((0, 98, 2.5), (200, 4, 3), 'Metal', 0.5); m.box((0, -98, 2.5), (200, 4, 3), 'Metal', 0.5)

@asset('SM_Floor_Plate_200')
def _(m):
    m.box((0, 0, 1.5), (196, 196, 3), 'Metal', 1)
    for x in (-60, 0, 60):
        for y in (-60, 0, 60): m.box((x, y, 3.3), (46, 6, 1.2), 'Concrete', 0.3, rot=(0, 0, 45)); m.box((x, y, 3.3), (46, 6, 1.2), 'Concrete', 0.3, rot=(0, 0, -45))
    for sx in (-1, 1):
        for sy in (-1, 1): m.cyl((sx * 90, sy * 90, 3.5), 4, 2, 'Black', 6)

@asset('SM_Floor_Hazard_200')
def _(m):
    m.box((0, 0, 1.5), (200, 40, 3), 'Yellow', 0.5)
    n = 10; w = 200 / n
    for i in range(n):
        xa = -100 + i * w
        m.prism([(xa, -20), (xa + w / 2, -20), (min(xa + w / 2 + 40, 100), 20), (min(xa + 40, 100), 20)], 'XY', 3, 3.4, 'Black') if xa + w / 2 + 40 <= 100 else None

@asset('SM_Vent_Rib')
def _(m):
    m.box((0, 0, 250), (12, 200, 14), 'Rust', 1); m.box((0, -93, 125), (12, 14, 250), 'Rust', 1); m.box((0, 93, 125), (12, 14, 250), 'Rust', 1)
    m.box((0, 0, 7), (12, 200, 14), 'Metal', 1)
    for y in (-93, 93):
        for z in (30, 125, 220): m.cyl((7, y, z), 3.5, 3, 'Metal', 6, axis='X')

@asset('SM_Vent_Grate')
def _(m):
    m.box((0, 0, 120), (6, 200, 240), 'Metal', 1)
    for y in range(-90, 91, 20): m.box((4, y, 120), (3, 6, 224), 'Black', 0.5)
    for z in (30, 120, 210): m.box((5.5, 0, z), (3, 196, 8), 'Metal', 0.5)
    for y in (-92, 92):
        for z in (14, 226): m.cyl((6, y, z), 4, 3, 'Metal', 6, axis='X')

@asset('SM_Vent_Fan')
def _(m):
    m.cyl((0, 0, 0), 55, 12, 'Metal', 12, axis='X', bevel=1.5); m.cyl((6, 0, 0), 45, 4, 'Black', 12, axis='X'); m.cyl((10, 0, 0), 12, 10, 'Metal', 8, axis='X')
    for a in range(6): m.box((9, 0, 0), (3, 14, 40), 'Metal', 0.6, rot=(a * 60, 0, 0)) if False else m.box((10, 0, 0), (3, 12, 76), 'Metal', 0.6, rot=(a * 30, 0, 0))

print("KIT DONE")
