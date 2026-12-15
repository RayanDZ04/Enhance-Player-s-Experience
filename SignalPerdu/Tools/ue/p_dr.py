AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
p = "/Game/Signal/Blueprints/BP_Dresser"
if EAL.does_asset_exist(p): EAL.delete_asset(p)
fac = unreal.BlueprintFactory(); fac.set_editor_property("parent_class", unreal.Actor)
bp = AT.create_asset("BP_Dresser", "/Game/Signal/Blueprints", unreal.Blueprint, fac)
unreal.BlueprintEditorLibrary.compile_blueprint(bp); EAL.save_asset(p); "created"
