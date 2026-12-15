import os, glob
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
EAL = unreal.EditorAssetLibrary
P = "/Game/Signal/Materials"
low = unreal.load_asset(f"{P}/M_LowPoly")
def mi(name, col, scal=None):
    full = f"{P}/Instances/{name}"
    if EAL.does_asset_exist(full): EAL.delete_asset(full)
    i = AT.create_asset(name, f"{P}/Instances", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(i, low)
    MEL.set_material_instance_vector_parameter_value(i, "Color", unreal.LinearColor(*col, 1))
    for k, v in (scal or {}).items(): MEL.set_material_instance_scalar_parameter_value(i, k, v)
for n, c, s in (("MI_Yellow", (0.85, 0.55, 0.02), {"Variation": 0.05}), ("MI_Black", (0.025, 0.025, 0.03), {"Variation": 0.03}),
                ("MI_RedPaint", (0.45, 0.04, 0.03), {}), ("MI_Teal", (0.04, 0.26, 0.30), {"Metallic": 0.2}),
                ("MI_Orange", (0.65, 0.20, 0.03), {"Metallic": 0.2})):
    mi(n, c, s)
SRC = "C:/Users/mathi/Desktop/Sprint 3/SourceMeshes"
DST = "/Game/Signal/Meshes"
tasks = []
for f in sorted(glob.glob(SRC + "/*.fbx")):
    name = os.path.splitext(os.path.basename(f))[0]
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", f); t.set_editor_property("destination_path", DST); t.set_editor_property("destination_name", name)
    t.set_editor_property("automated", True); t.set_editor_property("replace_existing", True); t.set_editor_property("save", False)
    o = unreal.FbxImportUI()
    o.set_editor_property("import_mesh", True); o.set_editor_property("import_materials", False); o.set_editor_property("import_textures", False)
    o.set_editor_property("import_as_skeletal", False); o.set_editor_property("import_animations", False)
    o.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    d = o.static_mesh_import_data
    d.set_editor_property("combine_meshes", True); d.set_editor_property("auto_generate_collision", False)
    d.set_editor_property("generate_lightmap_u_vs", False); d.set_editor_property("build_nanite", False)
    t.set_editor_property("options", o); tasks.append(t)
AT.import_asset_tasks(tasks)
out = []
for t in tasks:
    name = t.get_editor_property("destination_name")
    m = unreal.load_asset(f"{DST}/{name}")
    if not m: out.append(f"MISSING {name}"); continue
    for i, sm in enumerate(m.static_materials):
        slot = str(sm.material_slot_name)
        base = slot.split("_Glow")[0] if False else slot
        mat = unreal.load_asset(f"{P}/Instances/MI_{base}")
        if mat: m.set_material(i, mat)
        else: out.append(f"no material for {name} slot {slot}")
    bs = m.get_editor_property("body_setup")
    bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    EAL.save_asset(f"{DST}/{name}")
for n in ("SM_WallDress_A_500", "SM_Portal_500x450", "SM_Crate_100", "SM_Container_Teal", "SM_DoorPanel"):
    m = unreal.load_asset(f"{DST}/{n}"); b = m.get_bounds()
    out.append(f"{n} origin={b.origin} ext={b.box_extent}")
"\n".join(out)
