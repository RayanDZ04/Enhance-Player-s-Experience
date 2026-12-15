EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
k = {"Quai": 0.55, "Arena": 0.8, "Cor": 0.6, "Room": 0.8, "Exit": 0.22}
for a in EAS.get_all_level_actors():
    lab = a.get_actor_label(); f = str(a.get_folder_path())
    if f == "Level/Light" and lab.endswith("_Light"):
        for p, m in k.items():
            if lab.startswith(p):
                c = a.point_light_component; c.set_intensity(c.intensity * m); break
    if lab == "PP_Retro":
        s = a.settings; s.set_editor_property("auto_exposure_bias", -0.35); s.set_editor_property("vignette_intensity", 0.28); a.set_editor_property("settings", s)
    if lab == "Sun_Dusk": a.light_component.set_intensity(1.6)
    if lab == "Exit_CoreLight": a.point_light_component.set_intensity(12000.0)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
"tuned"
