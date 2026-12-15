AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
SDL = unreal.SubobjectDataBlueprintFunctionLibrary
BPD = "/Game/Signal/Blueprints"
CUBE = unreal.load_asset("/Engine/BasicShapes/Cube"); CYL = unreal.load_asset("/Engine/BasicShapes/Cylinder"); SPH = unreal.load_asset("/Engine/BasicShapes/Sphere")
MI = lambda n: unreal.load_asset(f"/Game/Signal/Materials/Instances/{n}")
SND = lambda n: unreal.load_asset(f"/Game/Signal/Audio/{n}")
log = []

def make_bp(name, parent=unreal.Actor, ftype=None):
    path = f"{BPD}/{name}"
    if EAL.does_asset_exist(path): EAL.delete_asset(path)
    if ftype is not None:
        fac = unreal.BlueprintFunctionLibraryFactory()
    else:
        fac = unreal.BlueprintFactory(); fac.set_editor_property("parent_class", parent)
    return AT.create_asset(name, BPD, unreal.Blueprint, fac)

def comp(bp, name, cls, parent_handle=None, **props):
    handles = sub.k2_gather_subobject_data_for_blueprint(bp)
    ph = parent_handle or handles[0]
    p = unreal.AddNewSubobjectParams(); p.set_editor_property("parent_handle", ph); p.set_editor_property("new_class", cls); p.set_editor_property("blueprint_context", bp)
    h, fail = sub.add_new_subobject(p)
    sub.rename_subobject(h, unreal.Text(name))
    o = SDL.get_object(sub.k2_find_subobject_data_from_handle(h))
    for k, v in props.items(): o.set_editor_property(k, v)
    return h, o

def mesh(bp, name, m, mat, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), parent=None, collide=True):
    h, o = comp(bp, name, unreal.StaticMeshComponent, parent, static_mesh=m,
                relative_location=unreal.Vector(*loc), relative_rotation=unreal.Rotator(rot[0], rot[1], rot[2]), relative_scale3d=unreal.Vector(*scale))
bp = make_bp("BP_BodyPart")
h, o = comp(bp, "Mesh", unreal.StaticMeshComponent)
o.set_collision_profile_name("NoCollision")
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
EAL.save_asset(f"{BPD}/BP_BodyPart")
"body part bp ok"
