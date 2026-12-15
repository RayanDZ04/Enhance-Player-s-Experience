import json
V = unreal.Vector; ML = unreal.MathLibrary
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
S = unreal.RelativeTransformSpace.RTS_COMPONENT
m = unreal.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
a = EAS.spawn_actor_from_object(m, V(0, 0, 8000)); c = a.get_component_by_class(unreal.SkeletalMeshComponent)
B = lambda n: c.get_socket_transform(n, S)
P = lambda n: B(n).translation
parts = []
def add(bone, mesh, loc, rot=None, scale=(1, 1, 1), look=None, tag="body"):
    if look is not None:
        r = ML.find_look_at_rotation(V(*loc), V(*look))
    else: r = rot if rot is not None else unreal.Rotator(0, 0, 90)
    want = unreal.Transform(V(*loc), r, V(*scale))
    rel = ML.make_relative_transform(want, B(bone))
    rr = rel.rotation.rotator()
    parts.append({"bone": bone, "mesh": mesh, "loc": [rel.translation.x, rel.translation.y, rel.translation.z], "rot": [rr.roll, rr.pitch, rr.yaw], "scale": [rel.scale3d.x, rel.scale3d.y, rel.scale3d.z], "tag": tag})
def limb(bone, p0, p1, diam, tag="body"):
    a0, a1 = P(p0), P(p1); L = (a1 - a0).length()
    add(bone, "SM_CB_LimbSeg", (a0.x, a0.y, a0.z), look=(a1.x, a1.y, a1.z), scale=(L / 100.0, diam / 100.0, diam / 100.0), tag=tag)
def vec(n, dx=0, dy=0, dz=0): p = P(n); return (p.x + dx, p.y + dy, p.z + dz)
add("pelvis", "SM_CB_Pelvis", (0, 2.5, 95))
add("spine_03", "SM_CB_Torso", (0, 3, 128))
add("head", "SM_CB_Helmet", (0, 1, 173))
limb("neck_01", "neck_01", "head", 9)
for s, sg in (("l", 1), ("r", -1)):
    add(f"upperarm_{s}", "SM_CB_Pad", vec(f"upperarm_{s}", sg * 2, 0, 5), rot=unreal.Rotator(0, 0, 90), tag="arm")
    limb(f"upperarm_{s}", f"upperarm_{s}", f"lowerarm_{s}", 10, "arm")
    limb(f"lowerarm_{s}", f"lowerarm_{s}", f"hand_{s}", 8.5, "arm")
    h = P(f"hand_{s}"); lw = P(f"lowerarm_{s}"); d = (h - lw); d = d / d.length()
    add(f"hand_{s}", "SM_CB_Fist", (h.x + d.x * 6, h.y + d.y * 6, h.z + d.z * 6), look=(h.x + d.x * 20, h.y + d.y * 20, h.z + d.z * 20), tag="arm")
    limb(f"thigh_{s}", f"thigh_{s}", f"calf_{s}", 15)
    limb(f"calf_{s}", f"calf_{s}", f"foot_{s}", 11)
    cf = P(f"calf_{s}"); add(f"calf_{s}", "SM_CB_Knee", (cf.x, cf.y + 7, cf.z + 2), rot=unreal.Rotator(0, 0, 90))
    ft = P(f"foot_{s}"); add(f"foot_{s}", "SM_CB_Boot", (ft.x, ft.y + 1, ft.z + 3), rot=unreal.Rotator(0, 0, 90))
EAS.destroy_actor(a)
json.dump(parts, open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "parts.json"), "w"))
f"{len(parts)} parts"
