path = "/Game/Signal/UI/WBP_SignalHUD"
W = lambda n: unreal.find_object(None, f"{path}.WBP_SignalHUD:WidgetTree.{n}")
ref = W("ObjectiveLabel").get_editor_property("font"); reg = W("ObjectiveText").get_editor_property("font")
for n, sz, f in (("ComboText", 54, ref), ("ScoreText", 22, ref), ("RulesText", 15, reg)):
    ft = f; ft.set_editor_property("size", sz); W(n).set_editor_property("font", ft)
W("RulesText").set_editor_property("text", unreal.Text("REGLES\n- CLIC : laser (recul + flash), vise les rouges\n- ESPACE x2 : double saut, bouge sans arret\n- Les ennemis rouges te tirent dessus\n- Kills enchaines = COMBO et SCORE (effets de plus en plus forts)\n- Suis le fil de lumiere jusqu'a la sortie"))
unreal.EditorAssetLibrary.save_asset(path); "ok"
