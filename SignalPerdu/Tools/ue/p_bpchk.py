EAL = unreal.EditorAssetLibrary
out = []; n = 0
for p in EAL.list_assets("/Game/Signal", recursive=True, include_folder=False):
    a = unreal.load_asset(p.split(".")[0])
    if isinstance(a, unreal.Blueprint) and not isinstance(a, unreal.AnimBlueprint):
        n += 1
        try:
            unreal.BlueprintEditorLibrary.compile_blueprint(a)
            st = str(a.get_editor_property("status"))
            if "UP_TO_DATE" not in st and "UPTODATE" not in st.replace("_", ""): out.append(f"{p} -> {st}")
        except Exception as e: out.append(f"EXC {p} {str(e)[:120]}")
"\n".join(out) or f"{n} BP Signal compiles sans erreur"
