import sys, json
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import ue
BT = "BlueprintToolsets.BlueprintToolset"; DSL = "BlueprintToolsets.BlueprintDslToolset"
def rv(res):
    r = res.get("result", {})
    if "error" in res: return "RPCERR " + json.dumps(res["error"])
    txt = "".join(c.get("text", "") for c in r.get("content", []))
    return ("TOOL_ERROR " if r.get("isError") else "") + txt
def var(bp, name, typ, default=None, editable=False):
    o = rv(ue.ts(BT, "AddVariable", {"blueprint": {"refPath": bp}, "variableName": name, "typeName": typ}))
    if "TOOL_ERROR" in o and "already" not in o.lower(): print("var", name, o[:300])
    if editable:
        ue.ts(BT, "SetVariableInstanceEditable", {"blueprint": {"refPath": bp}, "variableName": name, "bInstanceEditable": True})
def write(bp, dsl, scope=""):
    o = rv(ue.ts(DSL, "Write", {"assetPath": bp, "dsl": dsl, "scope": scope}))
    ok = not o.startswith("TOOL_ERROR")
    print("WRITE", bp, "OK" if ok else "FAIL"); 
    if not ok: print(o[:4000])
    else:
        try:
            j = json.loads(o); w = j.get("returnValue", j)
            if isinstance(w, dict) and w.get("warnings"): print("warnings:", json.dumps(w["warnings"], ensure_ascii=False)[:1500])
        except Exception: pass
    return ok
def compile(bp):
    o = rv(ue.ts(BT, "CompileBlueprint", {"blueprint": {"refPath": bp}}))
    print("COMPILE", bp, "FAIL " + o[:3000] if o.startswith("TOOL_ERROR") else "OK")
def read(bp, scope="", maxc=12000):
    o = rv(ue.ts(DSL, "Read", {"assetPath": bp, "scope": scope}))
    try: o = json.loads(o).get("returnValue", o)
    except Exception: pass
    if not isinstance(o, str): o = json.dumps(o, ensure_ascii=False)
    return o[:maxc]
