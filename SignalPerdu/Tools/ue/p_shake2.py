AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
out = []
specs = {
    "CS_Shot": (0.16, 2.2, 0.7, 1.6, 26.0, 2.0),
    "CS_Hit": (0.22, 1.0, 1.4, 2.5, 30.0, 2.5),
    "CS_Kill": (0.6, 3.0, 3.5, 4.0, 20.0, 6.0),
}
for n, (dur, p, y, r, f, l) in specs.items():
    path = f"/Game/Signal/Feedback/{n}"
    if EAL.does_asset_exist(path): EAL.delete_asset(path)
    fac = unreal.BlueprintFactory(); fac.set_editor_property("parent_class", unreal.CameraShakeBase)
    bp = AT.create_asset(n, "/Game/Signal/Feedback", unreal.Blueprint, fac)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    cdo = unreal.get_default_object(unreal.EditorAssetLibrary.load_blueprint_class(path))
    pat = unreal.new_object(unreal.WaveOscillatorCameraShakePattern, outer=cdo)
    pat.set_editor_property("duration", dur)
    pat.set_editor_property("blend_in_time", 0.02); pat.set_editor_property("blend_out_time", dur * 0.6)
    def osc(amp, freq):
        o = unreal.WaveOscillator(); o.set_editor_property("amplitude", amp); o.set_editor_property("frequency", freq); return o
    pat.set_editor_property("pitch", osc(p, f)); pat.set_editor_property("yaw", osc(y, f * 0.9)); pat.set_editor_property("roll", osc(r, f * 1.1))
    pat.set_editor_property("y", osc(l, f)); pat.set_editor_property("z", osc(l, f * 1.2))
    pat.set_editor_property("fov", osc(l * 0.3, f * 0.5))
    cdo.set_editor_property("root_shake_pattern", pat)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    EAL.save_asset(path)
    out.append(f"{n}: {type(cdo.get_editor_property('root_shake_pattern')).__name__}")
out
