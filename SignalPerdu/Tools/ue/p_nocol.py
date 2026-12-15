sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SDL = unreal.SubobjectDataBlueprintFunctionLibrary
out = []
for p, names in (("/Game/Signal/Blueprints/BP_BodyPart", ("Mesh",)), ("/Game/Signal/Blueprints/BP_LightBurst", ("Orb",)), ("/Game/Variant_Shooter/Blueprints/Pickups/Projectiles/BP_ShooterProjectile_Bullet", ("Beam", "Core"))):
    b = unreal.load_asset(p)
    for h in sub.k2_gather_subobject_data_for_blueprint(b):
        o = SDL.get_object(sub.k2_find_subobject_data_from_handle(h))
        if o.get_name().replace("_GEN_VARIABLE", "") in names:
            o.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            o.set_editor_property("can_character_step_up_on", unreal.CanBeCharacterBase.ECB_NO)
            out.append(f"{o.get_name()} {o.get_collision_enabled()}")
    unreal.BlueprintEditorLibrary.compile_blueprint(b); unreal.EditorAssetLibrary.save_asset(p)
out
