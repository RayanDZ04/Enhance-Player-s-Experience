EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    if a.get_actor_label() == "Dresser": EAS.destroy_actor(a)
a = EAS.spawn_actor_from_class(unreal.EditorAssetLibrary.load_blueprint_class("/Game/Signal/Blueprints/BP_Dresser"), unreal.Vector(0, 0, 50)); a.set_actor_label("Dresser"); a.set_folder_path("Gameplay")
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True); "placed"
