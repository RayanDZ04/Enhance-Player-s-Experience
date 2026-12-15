EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
CUBE = unreal.load_asset("/Engine/BasicShapes/Cube")
MI = lambda n: unreal.load_asset(f"/Game/Signal/Materials/Instances/{n}")
SM = lambda n: unreal.load_asset(f"/Game/Signal/Meshes/{n}")
V = unreal.Vector; R = lambda y=0, p=0, r=0: unreal.Rotator(r, p, y)
BPC = lambda p: unreal.EditorAssetLibrary.load_blueprint_class(p)
# ---------- nettoyage : on retire l'ancienne géométrie, on garde gameplay/lumières globales ----------
for a in EAS.get_all_level_actors():
    f = str(a.get_folder_path()); lab = a.get_actor_label()
    if (f.startswith("Level/0") and not f.startswith("Level/07")) or f == "Level/Signs" or f == "Lighting/Lamps" or f.startswith("Level/Dress") or f.startswith("Level/Props") or f.startswith("Level/Light"):
        EAS.destroy_actor(a)
cnt = [0]
def box(folder, label, x0, x1, y0, y1, z0, z1, mat, collide=True):
    a = EAS.spawn_actor_from_object(CUBE, V((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    a.set_actor_scale3d(V(abs(x1 - x0) / 100, abs(y1 - y0) / 100, abs(z1 - z0) / 100))
    a.static_mesh_component.set_material(0, MI(mat))
    if not collide: a.static_mesh_component.set_collision_profile_name("NoCollision")
    a.set_actor_label(label); a.set_folder_path(folder); cnt[0] += 1
    return a
def put(folder, label, mesh, x, y, z=0, yaw=0, collide=True, mat=None, scale=1.0):
    a = EAS.spawn_actor_from_object(SM(mesh), V(x, y, z), R(yaw))
    if scale != 1.0: a.set_actor_scale3d(V(scale, scale, scale))
    if mat: a.static_mesh_component.set_material(0, MI(mat))
    if not collide: a.static_mesh_component.set_collision_profile_name("NoCollision")
    a.set_actor_label(label); a.set_folder_path(folder); cnt[0] += 1
    return a
def spawn(cls, loc, rot=R(), label=None, folder=None):
    a = EAS.spawn_actor_from_class(cls, V(*loc), rot)
    if label: a.set_actor_label(label)
    if folder: a.set_folder_path(folder)
    return a
T = 40
DR = "Level/Dress"; PR = "Level/Props"
def frange(a0, a1, skips):
    for c in range(a0 + 100, a1, 200):
        if not any(s0 <= c < s1 for s0, s1 in skips): yield c
def wall(tag, axis, fixed, a0, a1, H, yaw, skips=(), pil=True):
    for i, c in enumerate(frange(a0, a1, skips)):
        x, y = (c, fixed) if axis == "x" else (fixed, c)
        put(DR, f"{tag}_W{i}", f"SM_WallDress_{'AB'[(i // 1 + (i // 2)) % 2]}_{H}", x, y, 0, yaw, collide=False)
    if pil:
        for c in range(a0 + 200, a1, 400):
            if any(s0 - 30 <= c <= s1 + 30 for s0, s1 in skips): continue
            x, y = (c, fixed) if axis == "x" else (fixed, c)
            put(DR, f"{tag}_P{c}", f"SM_Pilaster_{H}", x, y, 0, yaw, collide=False)
def lamp(tag, x, y, z, yaw, col, inten, rad):
    put("Level/Light", f"{tag}_Fix", "SM_Lamp_Caged", x, y, z, yaw, collide=False)
    d = {0: (0, -45), 180: (0, 45), 90: (45, 0), -90: (-45, 0)}[yaw]
    l = spawn(unreal.PointLight, (x + d[0], y + d[1], z), label=f"{tag}_Light", folder="Level/Light")
    lc = l.point_light_component; lc.set_intensity(inten); lc.set_light_color(unreal.LinearColor(col[0] / 255, col[1] / 255, col[2] / 255, 1)); lc.set_attenuation_radius(rad)
def strip(tag, x, y, z, col=(255, 235, 200), inten=2200.0, rad=900.0):
    put("Level/Light", f"{tag}_Strip", "SM_LightStrip_200", x, y, z, 0, collide=False)
    l = spawn(unreal.PointLight, (x, y, z - 30), label=f"{tag}_Light", folder="Level/Light")
    lc = l.point_light_component; lc.set_intensity(inten); lc.set_light_color(unreal.LinearColor(col[0] / 255, col[1] / 255, col[2] / 255, 1)); lc.set_attenuation_radius(rad)
def hang(tag, x, y, ztop, col, inten, rad):
    put("Level/Light", f"{tag}_Hang", "SM_Lamp_Hanging", x, y, ztop, 0, collide=False)
    l = spawn(unreal.PointLight, (x, y, ztop - 90), label=f"{tag}_Light", folder="Level/Light")
    lc = l.point_light_component; lc.set_intensity(inten); lc.set_light_color(unreal.LinearColor(col[0] / 255, col[1] / 255, col[2] / 255, 1)); lc.set_attenuation_radius(rad)
def beams(tag, mesh, xs, ys, ztop):
    for x in xs:
        for j, y in enumerate(ys): put(PR, f"{tag}_B{x}_{j}", mesh, x, y, ztop, 0, collide=False)
def decal(tag, mesh, x, y, yaw=0):
    put(PR, f"{tag}", mesh, x, y, 0, yaw, collide=False)

# =============================== QUAI : x0..2000, y ±700, H500 ===============================
F = "Level/01_Quai"
box(F, "Quai_Floor", 0, 2000, -700, 700, -20, 0, "MI_Floor")
box(F, "Quai_Ceil", -T, 2000 + T, -700 - T, 700 + T, 500, 540, "MI_ConcreteDark")
box(F, "Quai_WallN", 0, 2000, 700, 700 + T, 0, 500, "MI_Concrete")
box(F, "Quai_WallBack", -T, 0, -700 - T, 700 + T, 0, 500, "MI_Concrete")
box(F, "Quai_WallS_a", 0, 1400, -700 - T, -700, 0, 500, "MI_Concrete")
box(F, "Quai_WallS_b", 1600, 2000, -700 - T, -700, 0, 500, "MI_Concrete")
box(F, "Quai_WallS_top", 1400, 1600, -700 - T, -700, 260, 500, "MI_Concrete")
wall("QuaiN", "x", 700, 0, 2000, 500, 0)
wall("QuaiS", "x", -700, 0, 2000, 500, 180, skips=[(1400, 1600)])
wall("QuaiBack", "y", 0, -700, 700, 500, 90)
wall("QuaiE", "y", 2000, -700, 700, 500, -90, skips=[(-300, 300)])
put(DR, "Portal_QuaiArena", "SM_Portal_600x400", 2000, 0, 0, 90, collide=False)
put(DR, "Portal_Vent1", "SM_Portal_200x260", 1500, -700, 0, 0, collide=False)
beams("QuaiBeam", "SM_Beam_600", (400, 1000, 1600), (-400, 400), 500)
for i, x in enumerate((250, 700, 1150, 1600)): strip(f"QuaiS{i}", x, 0, 500, inten=2600.0, rad=1000.0)
lamp("QuaiLampA", 500, 695, 330, 0, (255, 190, 120), 4500.0, 1000.0)
lamp("QuaiLampB", 1300, 695, 330, 0, (255, 190, 120), 4500.0, 1000.0)
lamp("QuaiLampC", 1000, -695, 330, 180, (255, 190, 120), 4000.0, 900.0)
# props quai
put(PR, "Quai_Terminal", "SM_Terminal", 38, -420, 0, -90)
put(PR, "Quai_Terminal2", "SM_Terminal", 38, 420, 0, -90)
put(PR, "Quai_Locker0", "SM_Locker", 34, 620, 0, -90); put(PR, "Quai_Locker1", "SM_Locker", 34, -620, 0, -90)
put(PR, "Quai_Shelf", "SM_Shelf", 1000, 670, 0, 0)
put(PR, "Quai_Gen", "SM_Generator", 700, 640, 0, 180)
for i, (m, x, y) in enumerate((("SM_Barrel_Red", 160, 640), ("SM_Barrel_Rust", 230, 660), ("SM_Barrel_Hazard", 1330, 640), ("SM_Barrel_Rust", 1850, 650), ("SM_Barrel_Red", 1900, 600))):
    put(PR, f"Quai_Barrel{i}", m, x, y, 0, i * 37)
for i, (m, x, y, yw) in enumerate((("SM_Crate_100", 1290, -620, 5), ("SM_Crate_60", 1290, -540, 20), ("SM_Crate_100", 1720, -630, 80), ("SM_Crate_150", 1800, -600, 0), ("SM_Crate_60", 1730, -540, 10), ("SM_Crate_100", 900, 600, 0), ("SM_Crate_60", 980, 620, 30), ("SM_Crate_60", 920, 590, 20))):
    a = put(PR, f"Quai_Crate{i}", m, x, y, 0 if i != 7 else 100, yw)
put(PR, "Quai_VentGrate", "SM_Vent_Grate", 1500, -650, 0, 90)
for i, (x, y) in enumerate(((600, 350), (600, -350), (1400, 350), (1000, -300), (300, 0))): decal(f"Quai_Grate{i}", "SM_Floor_Grate_200", x, y)
for i, x in enumerate((100, 300)): decal(f"Quai_Haz{i}", "SM_Floor_Hazard_200", x, 640, 0)
decal("Quai_Plate0", "SM_Floor_Plate_200", 1100, 200); decal("Quai_Plate1", "SM_Floor_Plate_200", 1900, -250)
put(PR, "Quai_Cable0", "SM_Cable_Swag_400", 400, 680, 440, 0, collide=False); put(PR, "Quai_Cable1", "SM_Cable_Swag_400", 1500, 680, 440, 0, collide=False)

# =============================== ARENE : x2000..4400, y ±1500, H700, ciel ouvert ===============================
F = "Level/02_Arena"
box(F, "Arena_Floor", 2000, 4400, -1500, 1500, -20, 0, "MI_Floor")
for nm, a in (("Arena_WallQuaiN", (2000 - T, 2000, 300, 1500, 0, 700)), ("Arena_WallQuaiS", (2000 - T, 2000, -1500, -300, 0, 700)), ("Arena_WallQuaiTop", (2000 - T, 2000, -300, 300, 400, 700)),
              ("Arena_WallN", (2000, 4400, 1500, 1500 + T, 0, 700)), ("Arena_WallS", (2000, 4400, -1500 - T, -1500, 0, 700)),
              ("Arena_WallEN", (4400, 4400 + T, 300, 1500, 0, 700)), ("Arena_WallES", (4400, 4400 + T, -1500, -300, 0, 700)), ("Arena_WallETop", (4400, 4400 + T, -300, 300, 500, 700))):
    box(F, nm, *a, "MI_ConcreteDark")
wall("ArN", "x", 1500, 2000, 4400, 700, 0); wall("ArS", "x", -1500, 2000, 4400, 700, 180)
wall("ArW", "y", 2000, 300, 1500, 700, 90); wall("ArW2", "y", 2000, -1500, -300, 700, 90)
wall("ArE", "y", 4400, 300, 1500, 700, -90); wall("ArE2", "y", 4400, -1500, -300, 700, -90)
put(DR, "Portal_ArenaCor", "SM_Portal_600x500", 4400, 0, 0, 90, collide=False)
for i, (x, y) in enumerate(((2800, 1100), (2800, -1100), (3700, 1100), (3700, -1100))): put(PR, f"Arena_Pillar{i}", "SM_Pillar_Hex_700", x, y, 0, 0)
beams("ArenaBeam", "SM_Beam_1000", (2400, 3000, 3600, 4200), (-1000, 0, 1000), 700)
for i, (x, y) in enumerate(((2400, 700), (2400, -700), (3000, 0), (3600, 700), (3600, -700), (4200, 0))): hang(f"ArenaH{i}", x, y, 654, (255, 120, 80), 7000.0, 1800.0)
# couvertures : conteneurs, barrières, caisses, barils
put(PR, "Arena_ContTeal", "SM_Container_Teal", 3300, -350, 0, 90)
put(PR, "Arena_ContOrange", "SM_Container_Orange", 2750, 600, 0, 0)
put(PR, "Arena_ContTeal2", "SM_Container_Teal", 3950, 700, 0, 90)
for i, (x, y, yw) in enumerate(((2500, -500, 90), (2500, -300, 90), (3000, -900, 0), (3300, 300, 0), (3300, 500, 0), (3700, -800, 0), (3900, -300, 90), (2650, 1250, 0))):
    put(PR, f"Arena_Barrier{i}", "SM_JerseyBarrier", x, y, 0, yw)
for i, (m, x, y) in enumerate((("SM_Crate_150", 2600, -1000), ("SM_Crate_100", 2720, -1020), ("SM_Crate_100", 2640, -1130), ("SM_Crate_150", 4000, 1250), ("SM_Crate_60", 3880, 1300), ("SM_Crate_100", 3100, 1250), ("SM_Crate_100", 4200, -1100))):
    put(PR, f"Arena_Crate{i}", m, x, y, 0, i * 23)
for i, (m, x, y) in enumerate((("SM_Barrel_Red", 3200, 900), ("SM_Barrel_Hazard", 3260, 930), ("SM_Barrel_Red", 3230, 990), ("SM_Barrel_Rust", 4100, -700), ("SM_Barrel_Red", 4150, -750), ("SM_Barrel_Hazard", 2300, 1400), ("SM_Barrel_Rust", 2350, -1400))):
    put(PR, f"Arena_Barrel{i}", m, x, y, 0, i * 31)
put(PR, "Arena_Gen", "SM_Generator", 3400, 1430, 0, 180); put(PR, "Arena_Shelf", "SM_Shelf", 2250, -1470, 0, 180)
for i, (x, y) in enumerate(((2400, 0), (3000, 400), (3000, -400), (3600, 0), (4100, 300))): decal(f"Arena_Plate{i}", "SM_Floor_Plate_200", x, y)
for i, x in enumerate(range(2100, 4400, 200)): decal(f"Arena_Haz{i}", "SM_Floor_Hazard_200", x, 1400 if i % 2 else -1400)
for i, (x, y) in enumerate(((2200, 250), (2200, -250), (4300, 250), (4300, -250))): decal(f"Arena_Grate{i}", "SM_Floor_Grate_200", x, y)

# =============================== COULOIR : x4400..6400, y ±300, H500 ===============================
F = "Level/03_Couloir"
box(F, "Cor_Floor", 4400, 6400, -300, 300, -20, 0, "MI_Floor")
box(F, "Cor_Ceil", 4400, 6400, -300 - T, 300 + T, 500, 540, "MI_ConcreteDark")
box(F, "Cor_WallN", 4400, 6400, 300, 300 + T, 0, 500, "MI_Concrete")
box(F, "Cor_WallS_a", 4400, 4600, -300 - T, -300, 0, 500, "MI_Concrete")
box(F, "Cor_WallS_b", 4800, 6400, -300 - T, -300, 0, 500, "MI_Concrete")
box(F, "Cor_WallS_top", 4600, 4800, -300 - T, -300, 260, 500, "MI_Concrete")
wall("CorN", "x", 300, 4400, 6400, 500, 0, pil=False); wall("CorS", "x", -300, 4400, 6400, 500, 180, skips=[(4600, 4800)], pil=False)
put(DR, "Portal_Vent3", "SM_Portal_200x260", 4700, -300, 0, 0, collide=False)
beams("CorBeam", "SM_Beam_600", (4600, 5000, 5400, 5800, 6200), (0,), 500)
for i, x in enumerate((4800, 5200, 5600, 6000)): strip(f"Cor{i}", x, 0, 500, (190, 215, 255), 2600.0, 800.0)
for i, x in enumerate((5000, 5800)): put(PR, f"Cor_Cable{i}", "SM_Cable_Swag_400", x, 290, 470, 0, collide=False)
put(PR, "Cor_Locker", "SM_Locker", 5300, 270, 0, 180); put(PR, "Cor_Barrel0", "SM_Barrel_Red", 5900, 250, 0); put(PR, "Cor_Barrel1", "SM_Barrel_Rust", 5950, 220, 0, 40)
put(PR, "Cor_Crate", "SM_Crate_60", 4950, -240, 0, 15)
for i, x in enumerate((4800, 5400, 6000)): decal(f"Cor_Grate{i}", "SM_Floor_Grate_200", x, 0)

# =============================== SALLE DES SIGNAUX : x6400..8400, y ±1100, H900 ===============================
F = "Level/04_SalleDesSignaux"
box(F, "Room_Floor", 6400, 8400, -1100, 1100, -20, 0, "MI_Floor")
box(F, "Room_Dais", 7200, 7800, -1000, 1000, 0, 20, "MI_ConcreteDark")
box(F, "Room_Ceil", 6400 - T, 8400 + T, -1100 - T, 1100 + T, 900, 940, "MI_ConcreteDark")
box(F, "Room_WallWN", 6400 - T, 6400, 300, 1100, 0, 900, "MI_ConcreteDark")
box(F, "Room_WallWS", 6400 - T, 6400, -1100, -300, 0, 900, "MI_ConcreteDark")
box(F, "Room_WallWTop", 6400 - T, 6400, -300, 300, 500, 900, "MI_ConcreteDark")
box(F, "Room_WallN", 6400, 8400, 1100, 1100 + T, 0, 900, "MI_ConcreteDark")
box(F, "Room_WallS", 6400, 8400, -1100 - T, -1100, 0, 900, "MI_ConcreteDark")
box(F, "Room_WallEN", 8400, 8400 + T, 500, 1100, 0, 900, "MI_ConcreteDark")
box(F, "Room_WallES", 8400, 8400 + T, -1100, -500, 0, 900, "MI_ConcreteDark")
box(F, "Room_WallETop", 8400, 8400 + T, -500, 500, 700, 900, "MI_ConcreteDark")
wall("RoomN", "x", 1100, 6400, 8400, 900, 0); wall("RoomS", "x", -1100, 6400, 8400, 900, 180)
wall("RoomW", "y", 6400, 300, 1100, 900, 90); wall("RoomW2", "y", 6400, -1100, -300, 900, 90)
wall("RoomE", "y", 8400, 500, 1100, 900, -90); wall("RoomE2", "y", 8400, -1100, -500, 900, -90)
put(DR, "Portal_CorRoom", "SM_Portal_600x500", 6400, 0, 0, 90, collide=False)
beams("RoomBeam", "SM_Beam_1100", (6800, 7500, 8150), (-550, 550), 900)
for i, (x, y) in enumerate(((7500, -750), (7500, -250), (7500, 250), (7500, 750))): hang(f"RoomH{i}", x, y, 854, (160, 185, 255), 6000.0, 1500.0)
for i, (x, y) in enumerate(((6800, 0), (8150, 0))): strip(f"RoomS{i}", x, y, 854, (170, 190, 255), 3500.0, 1500.0)
for i, (x, y, yw) in enumerate(((6430, 700, 90), (6430, -700, 90))): lamp(f"RoomLamp{i}", x, y, 380, yw, (160, 190, 255), 4500.0, 1200.0)
put(PR, "Room_TermL", "SM_Terminal", 6460, 600, 0, -90); put(PR, "Room_TermR", "SM_Terminal", 6460, -600, 0, -90)
put(PR, "Room_GenN", "SM_Generator", 7000, 1060, 0, 180); put(PR, "Room_GenS", "SM_Generator", 7000, -1060, 0, 0)
put(PR, "Room_ShelfN", "SM_Shelf", 8000, 1070, 0, 180); put(PR, "Room_ShelfS", "SM_Shelf", 8000, -1070, 0, 0)
for i, (m, x, y) in enumerate((("SM_Barrel_Red", 6550, 1000), ("SM_Barrel_Rust", 6620, 1040), ("SM_Barrel_Hazard", 6550, -1000), ("SM_Crate_100", 6600, -1030))): put(PR, f"Room_Prop{i}", m, x, y, 0, i * 40)
for i, (x, y) in enumerate(((6800, 0), (6800, 600), (6800, -600), (8000, 0), (8000, 600), (8000, -600))): decal(f"Room_Plate{i}", "SM_Floor_Plate_200", x, y)
for i, y in enumerate((-400, 0, 400)): decal(f"Room_Grate{i}", "SM_Floor_Grate_200", 7000, y)
put(PR, "Room_Cable0", "SM_Cable_Swag_400", 7000, 1090, 860, 0, collide=False); put(PR, "Room_Cable1", "SM_Cable_Swag_400", 7800, -1090, 860, 0, collide=False)

# =============================== SORTIE : x8400..9600, y ±500, H700 ===============================
F = "Level/05_Sortie"
box(F, "Exit_Floor", 8400, 9600, -500, 500, -20, 0, "MI_Floor")
box(F, "Exit_Ceil", 8400, 9600 + T, -500 - T, 500 + T, 700, 740, "MI_ConcreteDark")
box(F, "Exit_WallN", 8400, 9600, 500, 500 + T, 0, 700, "MI_Concrete")
box(F, "Exit_WallS", 8400, 9600, -500 - T, -500, 0, 700, "MI_Concrete")
box(F, "Exit_WallE", 9600, 9600 + T, -500, 500, 0, 700, "MI_Concrete")
wall("ExN", "x", 500, 8400, 9600, 700, 0); wall("ExS", "x", -500, 8400, 9600, 700, 180); wall("ExE", "y", 9600, -500, 500, 700, -90)
put(PR, "Exit_Pedestal", "SM_EmitterPedestal", 9350, 0, 0, 0, scale=1.4)
put(PR, "Exit_Core", "SM_BeaconGem", 9350, 0, 330, 0, collide=False, mat="MI_Glow_White", scale=0.7)
el = spawn(unreal.PointLight, (9350, 0, 330), label="Exit_CoreLight", folder="Level/Light"); el.point_light_component.set_intensity(60000.0); el.point_light_component.set_attenuation_radius(1800.0)
put(PR, "Exit_TermL", "SM_Terminal", 9540, 380, 0, 90); put(PR, "Exit_TermR", "SM_Terminal", 9540, -380, 0, 90)
beams("ExitBeam", "SM_Beam_1000", (8800, 9400), (0,), 700)
for i, x in enumerate((8800, 9400)): strip(f"Exit{i}", x, 0, 654, (255, 245, 220), 3000.0, 1100.0)

# =============================== CONDUIT (chemin alternatif) ===============================
F = "Level/06_Conduit"; VH = 260
def tube_floor_roof(n, x0, x1, y0, y1):
    box(F, f"{n}_Floor", x0, x1, y0, y1, -20, 0, "MI_ConcreteDark")
    box(F, f"{n}_Roof", x0 - T, x1 + T, y0 - T, y1 + T, VH, VH + T, "MI_Metal")
tube_floor_roof("V1", 1400, 1600, -1900, -700)
tube_floor_roof("V2", 1400, 4800, -1900, -1700)
tube_floor_roof("V3", 4600, 4800, -1900, -300)
box(F, "V1_WallW", 1400 - T, 1400, -1900 - T, -700 - T, 0, VH, "MI_Rust")
box(F, "V1_WallE", 1600, 1600 + T, -1700, -700 - T, 0, VH, "MI_Rust")
box(F, "V2_WallS", 1400 - T, 4800 + T, -1900 - T, -1900, 0, VH, "MI_Rust")
box(F, "V2_WallN", 1600, 4600, -1700, -1700 + T, 0, VH, "MI_Rust")
box(F, "V3_WallW", 4600 - T, 4600, -1700 + T, -300 - T, 0, VH, "MI_Rust")
box(F, "V3_WallE", 4800, 4800 + T, -1900, -300 - T, 0, VH, "MI_Rust")
for i, y in enumerate(range(-900, -1700, -200)): put(PR, f"V1_Rib{i}", "SM_Vent_Rib", 1500, y, 0, 90, collide=False)
for i, x in enumerate(range(1700, 4600, 200)): put(PR, f"V2_Rib{i}", "SM_Vent_Rib", x, -1800, 0, 0, collide=False)
for i, y in enumerate(range(-1500, -300, 200)): put(PR, f"V3_Rib{i}", "SM_Vent_Rib", 4700, y, 0, 90, collide=False)
put(PR, "V1_Fan", "SM_Vent_Fan", 1408, -1300, 170, 0, collide=False); put(PR, "V2_Fan", "SM_Vent_Fan", 3100, -1708, 170, 90, collide=False)
put(PR, "V_Crate", "SM_Crate_60", 3900, -1850, 0, 20)
for i, x in enumerate((2200, 3400, 4200)): decal(f"V2_Grate{i}", "SM_Floor_Grate_200", x, -1800, 90)

# =============================== FIL DE LUMIERE (inchangé) + PANNEAUX ===============================
def sign(txt, loc, yaw, size=60, col=(255, 190, 90)):
    a = spawn(unreal.TextRenderActor, loc, R(y=yaw), f"Sign_{txt[:10]}", "Level/Signs")
    tc = a.text_render; tc.set_text(unreal.Text(txt)); tc.set_world_size(size); tc.set_text_render_color(unreal.Color(col[0], col[1], col[2], 255))
    tc.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
sign("QUAI 01", (1990, 0, 455), 180)
sign("ARENE", (4390, 0, 545), 180)
sign("SALLE DES SIGNAUX", (6390, 0, 545), 180, 50)
sign("VENT-07", (1500, -696, 300), 90, 30, (230, 80, 255))
# ---------------- repositionnement du gameplay ----------------
mv = {"VentHint_Entree": (1500, -690, 290), "VentHint_V1": (1500, -1300, 235), "Obj_Vent": (1500, -900, 130), "Pickup_Rifle": (2550, -1000, 50)}
for a in EAS.get_all_level_actors():
    lab = a.get_actor_label()
    if lab in mv: a.set_actor_location(V(*mv[lab]), False, False)
    if lab == "VentHint_V2": a.set_actor_location(V(3100, -1800, 235), False, False)
    if lab == "Beacon_Bleu": a.set_actor_location(V(1750, 380, 0), False, False)
    if lab == "Exit_Light": EAS.destroy_actor(a)
LES.save_current_level()
f"level2 ok, actors added={cnt[0]}"
