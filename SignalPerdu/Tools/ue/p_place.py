sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
out = []
for p, names in (("/Game/Variant_Shooter/Blueprints/AI/BP_ShooterNPC", ("CharacterMesh0", "FirstPersonMesh_GEN_VARIABLE")), ("/Game/Variant_Shooter/Blueprints/BP_ShooterCharacter", ("CharacterMesh0", "FirstPersonMesh_GEN_VARIABLE"))):
    bp = unreal.load_asset(p)
    for h in sub.k2_gather_subobject_data_for_blueprint(bp):
        o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(sub.k2_find_subobject_data_from_handle(h))
        if isinstance(o, unreal.SkeletalMeshComponent):
            o.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
            out.append(f"{p.split('/')[-1]}:{o.get_name()}")
    unreal.BlueprintEditorLibrary.compile_blueprint(bp); unreal.EditorAssetLibrary.save_asset(p)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    if a.get_actor_label() == "Dresser": EAS.destroy_actor(a)
cls = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Signal/Blueprints/BP_Dresser")
a = EAS.spawn_actor_from_class(cls, unreal.Vector(0, 0, 50)); a.set_actor_label("Dresser"); a.set_folder_path("Gameplay")
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
"\n".join(out)
