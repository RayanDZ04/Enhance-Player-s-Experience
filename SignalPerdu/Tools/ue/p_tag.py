sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SDL = unreal.SubobjectDataBlueprintFunctionLibrary
p = "/Game/Variant_Shooter/Blueprints/Pickups/Projectiles/BP_ShooterProjectile_Bullet"; b = unreal.load_asset(p)
for h in sub.k2_gather_subobject_data_for_blueprint(b):
    o = SDL.get_object(sub.k2_find_subobject_data_from_handle(h))
    if o.get_name().startswith("Glow"): o.set_editor_property("component_tags", ["Beam"])
unreal.EditorAssetLibrary.save_asset(p)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    if a.get_actor_label() == "Juice": EAS.destroy_actor(a)
a = EAS.spawn_actor_from_class(unreal.EditorAssetLibrary.load_blueprint_class("/Game/Signal/Blueprints/BP_Juice"), unreal.Vector(0, 0, 80)); a.set_actor_label("Juice"); a.set_folder_path("Gameplay")
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True); "ok"
