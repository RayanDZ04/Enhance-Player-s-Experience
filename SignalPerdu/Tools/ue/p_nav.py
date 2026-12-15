EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); out = []
for a in EAS.get_all_level_actors():
    if a.get_class().get_name() in ("NavMeshBoundsVolume",) or a.get_actor_label().startswith("NavBounds"): EAS.destroy_actor(a)
v = EAS.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector(2200, 0, 400))
v.set_actor_label("NavBounds"); v.set_actor_scale3d(unreal.Vector(48, 26, 12)); v.set_folder_path("Gameplay")
for a in EAS.get_all_level_actors():
    if a.get_class().get_name() == "RecastNavMesh":
        try: a.set_editor_property("runtime_generation", unreal.RuntimeGenerationType.DYNAMIC); out.append("dynamic")
        except Exception as e: out.append(str(e)[:80])
unreal.SystemLibrary.execute_console_command(unreal.EditorLevelLibrary.get_editor_world(), "RebuildNavigation")
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
out
