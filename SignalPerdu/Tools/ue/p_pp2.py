MEL = unreal.MaterialEditingLibrary; EAL = unreal.EditorAssetLibrary
mpc = unreal.load_asset("/Game/Signal/Feedback/MPC_Feedback")
have = {p.get_editor_property("parameter_name") for p in mpc.get_editor_property("scalar_parameters")}
sc = list(mpc.get_editor_property("scalar_parameters"))
for n, v in (("Psy", 0.0), ("Shock", 1.0), ("Hue", 0.0), ("Zoom", 0.0), ("Glitch", 0.0)):
    if n not in have:
        p = unreal.CollectionScalarParameter(); p.set_editor_property("parameter_name", n); p.set_editor_property("default_value", v); sc.append(p)
mpc.set_editor_property("scalar_parameters", sc); EAL.save_asset("/Game/Signal/Feedback/MPC_Feedback")
pp = unreal.load_asset("/Game/Signal/Materials/M_PP_Retro")
MEL.delete_all_material_expressions(pp)
def ex(cls, x, y): return MEL.create_material_expression(pp, cls, x, y)
def mp(name, x, y):
    e = ex(unreal.MaterialExpressionCollectionParameter, x, y)
    e.set_editor_property("collection", mpc); e.set_editor_property("parameter_name", name); return e
names = ["PixelSize", "Levels", "FlashAmount", "Chroma", "Psy", "Shock", "Hue", "Zoom", "Glitch"]
code = r'''
float2 res = max(VS.xy / max(Pix, 1.0), float2(1.0, 1.0));
float2 uv = (floor(UV * res) + 0.5) / res;
float2 c = uv - 0.5;
float r = length(c);
float2 dir = c / max(r, 0.0001);
float edge = saturate(r * 2.0);
// shockwave ring (expanding), fades out as it grows
float ring = Shock * 0.85;
float d = r - ring;
float w = exp(-d * d * 260.0) * (1.0 - Shock);
uv += dir * w * 0.045;
// psychedelic wobble, stronger toward the edges
uv += float2(sin(uv.y * 20.0 + T * 5.0), cos(uv.x * 18.0 + T * 4.3)) * 0.0035 * Psy * (0.3 + edge);
// glitch: horizontal slice shifts
float band = floor(uv.y * 28.0);
float gl = step(0.82, frac(sin(band * 91.7 + floor(T * 18.0) * 13.1) * 437.5)) * Glitch;
uv.x += gl * 0.035;
// radial zoom blur + chromatic aberration
float2 ch = c * (Chr + 0.004 + w * 0.03);
float3 col = float3(0, 0, 0);
for (int i = 0; i < 6; i++)
{
    float k = 1.0 - Zoom * (i / 6.0) * (0.25 + edge);
    float2 u = 0.5 + (uv - 0.5) * k;
    col.r += SceneTextureLookup(saturate(u + ch), 14, false).r;
    col.g += SceneTextureLookup(saturate(u), 14, false).g;
    col.b += SceneTextureLookup(saturate(u - ch), 14, false).b;
}
col /= 6.0;
// hue rotation (YIQ) + saturation boost
float3 yiq = float3(dot(col, float3(0.299, 0.587, 0.114)), dot(col, float3(0.596, -0.274, -0.322)), dot(col, float3(0.211, -0.523, 0.312)));
float hh = Hue + Psy * sin(T * 1.7) * 0.6;
float cs = cos(hh); float sn = sin(hh);
yiq.yz = float2(yiq.y * cs - yiq.z * sn, yiq.y * sn + yiq.z * cs);
col = float3(yiq.x + 0.956 * yiq.y + 0.621 * yiq.z, yiq.x - 0.272 * yiq.y - 0.647 * yiq.z, yiq.x - 1.106 * yiq.y + 1.703 * yiq.z);
float lum = dot(col, float3(0.299, 0.587, 0.114));
col = lerp(lum.xxx, col, 1.0 + Psy * 0.9);
// posterize + vignette
col = floor(saturate(col) * Lv) / Lv;
col *= 1.0 - r * 0.28 * 2.0 * 0.5 - edge * edge * 0.12;
// colored flash, strongest at the edges (never the whole screen)
float fa = saturate(Flash * (0.25 + edge * 1.2));
col = lerp(col, FC.rgb, fa * 0.85);
return col;
'''
cu = ex(unreal.MaterialExpressionCustom, 300, 0)
ins = []
for n in ("UV", "VS", "T", "Pix", "Lv", "Flash", "Chr", "Psy", "Shock", "Hue", "Zoom", "Glitch", "FC"):
    i = unreal.CustomInput(); i.set_editor_property("input_name", n); ins.append(i)
cu.set_editor_property("inputs", ins); cu.set_editor_property("code", code)
cu.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3); cu.set_editor_property("description", "PsyPost")
def link(src, name, so=""): MEL.connect_material_expressions(src, so, cu, name)
link(ex(unreal.MaterialExpressionScreenPosition, -400, 0), "UV")
link(ex(unreal.MaterialExpressionViewSize, -400, 100), "VS")
link(ex(unreal.MaterialExpressionTime, -400, 200), "T")
for n, key, y in (("Pix", "PixelSize", 300), ("Lv", "Levels", 400), ("Flash", "FlashAmount", 500), ("Chr", "Chroma", 600), ("Psy", "Psy", 700), ("Shock", "Shock", 800), ("Hue", "Hue", 900), ("Zoom", "Zoom", 1000), ("Glitch", "Glitch", 1100)):
    link(mp(key, -400, y), n)
fc = ex(unreal.MaterialExpressionCollectionParameter, -400, 1200); fc.set_editor_property("collection", mpc); fc.set_editor_property("parameter_name", "FlashColor")
link(fc, "FC")
MEL.connect_material_property(cu, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
MEL.recompile_material(pp); EAL.save_asset("/Game/Signal/Materials/M_PP_Retro")
"pp ok"
