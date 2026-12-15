EAL = unreal.EditorAssetLibrary
path = "/Game/Signal/UI/WBP_SignalHUD"
T = "UMGEditor.WidgetBlueprintEditorSubsystem."
wbp = unreal.load_asset(path)
def W_(n): return unreal.find_object(None, f"{path}.WBP_SignalHUD:WidgetTree.{n}")
root = W_("Root")
for n in ("ComboText", "RulesText", "ScoreText"):
    if W_(n) is None:
        await call_tool(T + "CreateAndAddWidget", widgetBlueprint=wbp, widgetClass=unreal.TextBlock, widgetDisplayName=n, parentWidget=root)
font_obj = unreal.load_asset("/Engine/EngineFonts/RobotoMono")
def font(sz, face="Bold"):
    f = unreal.SlateFontInfo(); f.set_editor_property("font_object", font_obj); f.set_editor_property("typeface_font_name", face); f.set_editor_property("size", sz); f.set_editor_property("letter_spacing", 120); return f
def txt(w, s, sz, col, face="Bold"):
    w.set_editor_property("text", unreal.Text(s)); w.set_editor_property("font", font(sz, face))
    sc = unreal.SlateColor(); sc.set_editor_property("specified_color", unreal.LinearColor(*col)); w.set_editor_property("color_and_opacity", sc)
    w.set_editor_property("shadow_offset", unreal.Vector2D(2, 2)); w.set_editor_property("shadow_color_and_opacity", unreal.LinearColor(0, 0, 0, 0.85))
def slot(w, anchor, pos, align=(0, 0)):
    s = w.get_editor_property("slot"); a = unreal.Anchors()
    a.set_editor_property("minimum", unreal.Vector2D(*anchor)); a.set_editor_property("maximum", unreal.Vector2D(*anchor))
    s.set_anchors(a); s.set_position(unreal.Vector2D(*pos)); s.set_alignment(unreal.Vector2D(*align)); s.set_auto_size(True)
c, r, s = W_("ComboText"), W_("RulesText"), W_("ScoreText")
txt(c, "", 54, (1, 0.8, 0.2, 1)); slot(c, (1, 0), (-48, 60), (1, 0)); c.set_editor_property("justification", unreal.TextJustify.RIGHT); c.set_editor_property("render_transform_pivot", unreal.Vector2D(1, 0.5))
txt(s, "SCORE 0", 20, (0.9, 0.95, 1, 1)); slot(s, (1, 0), (-48, 28), (1, 0)); s.set_editor_property("justification", unreal.TextJustify.RIGHT)
txt(r, "REGLES\n- Clic : laser (recul + combo)\n- Saut x2 : reste en mouvement\n- Rouge = ennemi, il te vise aussi\n- Kills enchaines = combo x score\n- Suis le fil de lumiere jusqu'a la sortie", 13, (0.75, 0.85, 0.9, 0.85), "Regular")
slot(r, (0, 1), (48, -150), (0, 0))
for w in (c, r, s): await call_tool(T + "ToggleWidgetAsVariable", widgetBlueprint=wbp, widget=w, bIsVariable=True)
await call_tool(T + "CompileWidgetBlueprint", widgetBlueprint=wbp); EAL.save_asset(path)
"hud ok"
