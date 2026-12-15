"""Personnages et armes low poly sur mesure (Blender). Usage : blender -b -P Tools/chars.py -- <sortie>
Repère personnage : avant +X, haut +Z. Armes : canon vers -Y Blender (= +Y Unreal), poignée à l'origine."""
import os, sys
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit.py"), encoding="utf-8").read()
exec(compile(_src.split("# ====================================================================== ARCHITECTURE")[0], "kit_head", "exec"))

@asset('SM_CB_LimbSeg')
def _(m):
    m.cyl((50, 0, 0), 50, 100, 'Metal', 6, r2=38, axis='X', bevel=2)
    m.cyl((3, 0, 0), 57, 8, 'ConcreteDark', 6, axis='X', bevel=1.5); m.cyl((97, 0, 0), 44, 6, 'Black', 6, axis='X')

@asset('SM_CB_Pelvis')
def _(m):
    m.box((0, 0, 0), (24, 36, 18), 'ConcreteDark', 2.5); m.box((0, 0, 6), (27, 39, 6), 'Yellow', 1.2)
    m.box((13.8, 0, 6), (2, 8, 5), 'Glow_Yellow', 0.5); m.box((5, 0, -10), (10, 14, 6), 'Metal', 1.5)
    for s in (-1, 1): m.box((0, s * 20, -2), (10, 6, 12), 'Metal', 1.5)

@asset('SM_CB_Torso')
def _(m):
    m.box((0, 0, 0), (24, 40, 44), 'Metal', 3.5); m.box((10, 0, 4), (8, 36, 30), 'ConcreteDark', 2.5)
    m.box((14.2, 0, 6), (2, 10, 12), 'Glow_Red', 0.5)
    for z in (-6, -10, -14): m.box((14, 0, z), (2, 24, 2), 'Black', 0.4)
    m.box((0, 0, 24), (26, 50, 8), 'Metal', 2); m.cyl((0, 0, 31), 12, 8, 'Black', 8)
    m.box((-17, 0, 0), (12, 30, 36), 'Rust', 2.5)
    for s in (-1, 1): m.box((-23.2, s * 8, 2), (2, 4, 28), 'Glow_Yellow', 0.5)
    m.box((0, 0, -26), (20, 34, 10), 'Black', 2)

@asset('SM_CB_Helmet')
def _(m):
    m.box((0, 0, 0), (24, 22, 26), 'Metal', 5); m.box((0, 0, 15), (20, 6, 5), 'ConcreteDark', 1.5)
    m.box((11.6, 0, 2), (2, 18, 6), 'Glow_Red', 0.5); m.box((8, 0, -11), (10, 18, 8), 'ConcreteDark', 2)
    for s in (-1, 1): m.box((0, s * 12, 0), (10, 3, 12), 'Black', 1)
    m.cyl((-4, 8, 22), 0.9, 16, 'Black', 5); m.cyl((-4, 8, 30.5), 1.6, 2, 'Glow_Red', 6)

@asset('SM_CB_Pad')
def _(m):
    m.box((0, 0, 0), (20, 24, 12), 'Metal', 3); m.box((0, 0, 6.5), (18, 22, 1.5), 'Yellow', 0.5)
    for s in (-1, 1): m.cyl((s * 6, 0, 7.5), 1.5, 1.5, 'Black', 6)

@asset('SM_CB_Fist')
def _(m):
    m.box((0, 0, 0), (10, 12, 12), 'Black', 2.5); m.box((4, 0, 3), (3, 10, 6), 'Metal', 1); m.box((-6, 0, 0), (4, 13, 13), 'Yellow', 1)

@asset('SM_CB_Boot')
def _(m):
    m.box((7, 0, -6), (24, 13, 16), 'Black', 3); m.box((8, 0, -14), (30, 14, 4), 'ConcreteDark', 1.5)
    m.box((19, 0, -8), (8, 12, 10), 'Metal', 2); m.box((0, 0, 2), (14, 14, 6), 'Yellow', 1.2)

@asset('SM_CB_Knee')
def _(m):
    m.box((0, 0, 0), (7, 12, 12), 'Metal', 2.5); m.box((3.6, 0, 0), (1.5, 6, 6), 'Glow_Yellow', 0.4)

# ------------------------------------------------------------ ARMES (canon = +Y Unreal)
def wasset(name):
    def deco(fn):
        m = M(name); fn(m)
        bmesh.ops.transform(m.bm, matrix=Matrix.Diagonal((1, -1, 1, 1)), verts=m.bm.verts)
        bmesh.ops.reverse_faces(m.bm, faces=m.bm.faces[:])
        m.export(); return fn
    return deco
@wasset('SM_Gun_Rifle')
def _(m):
    m.box((0, 11, 8), (5.5, 42, 12), 'Metal', 1.5)                      # carcasse y -10..32
    m.box((0, 11, 15), (3, 36, 2.5), 'ConcreteDark', 0.8)               # rail
    m.box((0, -3, 0), (4.5, 8, 11), 'Black', 1.5)                       # poignée
    m.box((0, 20, 0), (4.5, 14, 6), 'ConcreteDark', 1.2)                # garde-main
    m.box((0, -19, 6), (5.5, 18, 12), 'Rust', 1.5)                      # crosse
    m.box((0, 5, -4), (4.5, 8, 16), 'Black', 1.2)                       # chargeur
    m.cyl((0, 42, 10), 2.6, 19, 'Metal', 8, axis='Y', bevel=0.6)        # canon
    for y in (36, 41, 46): m.cyl((0, y, 10), 3.5, 2.2, 'Glow_Blue', 8, axis='Y')
    m.cyl((0, 51, 10), 3.3, 2, 'Black', 8, axis='Y')
    m.box((2.9, 14, 9), (0.8, 18, 3), 'Glow_Blue', 0.3); m.box((-2.9, 14, 9), (0.8, 18, 3), 'Glow_Blue', 0.3)
    m.box((0, 24, 18.5), (2, 3, 3), 'Black', 0.5); m.box((0, 24, 19.5), (1.2, 0.6, 1.2), 'Glow_Red', 0.2)
    for k in range(3): m.box((0, -22 + k * 4, 12.2), (4, 1.4, 1), 'Black', 0.2)
@wasset('SM_Gun_Pistol')
def _(m):
    m.box((0, 7, 9), (4.8, 24, 7), 'Metal', 1.2)                         # culasse y -5..19
    m.box((0, 7, 12.8), (2.6, 22, 1.2), 'Black', 0.4)
    m.box((0, 0, 1.5), (4.4, 8, 15), 'Black', 1.5, rot=(8, 0, 0))        # poignée
    m.box((0, 7, 4.3), (3.6, 15, 3), 'ConcreteDark', 0.8)                # armature
    m.box((0, 5, 4), (0.8, 6, 3), 'Black', 0.2)
    m.cyl((0, 20, 8.4), 1.6, 3, 'Glow_Yellow', 8, axis='Y')
    m.box((0, 12, 13.6), (1.6, 2, 2), 'Black', 0.4); m.box((0, 1, 13.6), (1.6, 2, 2), 'Black', 0.4)
    m.box((2.55, 8, 9.5), (0.6, 12, 2), 'Glow_Yellow', 0.2); m.box((-2.55, 8, 9.5), (0.6, 12, 2), 'Glow_Yellow', 0.2)
@wasset('SM_Gun_Launcher')
def _(m):
    m.cyl((0, 14, 11), 7, 70, 'Teal', 10, axis='Y', bevel=1.2)           # tube y -21..49
    for y in (-8, 6, 20, 34): m.cyl((0, y, 11), 8, 4, 'Black', 10, axis='Y', bevel=0.8)
    m.cyl((0, 52, 11), 8.4, 6, 'Metal', 10, axis='Y', bevel=1); m.cyl((0, 54.5, 11), 6, 1.5, 'Glow_Green', 10, axis='Y')
    m.box((0, 14, 19.5), (3, 56, 3), 'ConcreteDark', 0.8); m.box((0, 30, 22), (2.4, 3, 3), 'Black', 0.5); m.box((0, 30, 23.8), (1.2, 0.8, 1.2), 'Glow_Green', 0.2)
    m.box((0, 0, 0), (5, 9, 13), 'Black', 1.5); m.box((0, 22, 3), (4.5, 12, 6), 'Metal', 1.2)
    m.box((0, -27, 9), (5.5, 12, 10), 'Rust', 1.5)
    m.cyl((0, 8, 11), 8.2, 12, 'Glow_Neon', 10, axis='Y'); m.cyl((0, 8, 11), 7.4, 15, 'Black', 10, axis='Y')
    m.box((6.6, 16, 11), (1, 18, 2), 'Glow_Green', 0.2); m.box((-6.6, 16, 11), (1, 18, 2), 'Glow_Green', 0.2)
print("CHARS DONE")
