import sys, time, json, base64; sys.path.insert(0, '.')
import ue
def world():
    r = ue.ts(ue.PY, "execute_python", {"script": {"content": "unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world().get_path_name()", "language": "Python"}})
    t = "".join(c.get("text","") for c in r["result"]["content"]); return json.loads(t)["returnValue"]
def cap(name, w):
    r = ue.ts("SceneCaptureToolset.SceneCaptureToolset", "CaptureGameViewport", {"world": {"refPath": w}, "maxResolution": 960})
    for c in r["result"].get("content", []):
        if c.get("type") == "image":
            open(name, "wb").write(base64.b64decode(c["data"])); return name
    return "noimg " + json.dumps(r)[:300]
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "restart":
        ue.ts("EditorToolset.EditorAppToolset", "StopPIE", {}); time.sleep(1)
        ue.ts("EditorToolset.EditorAppToolset", "StartPIE", {})
        t0 = time.time(); w = world()
        for tag, at in zip(sys.argv[2::2], sys.argv[3::2]):
            while time.time() - t0 < float(at): time.sleep(0.05)
            print(tag, round(time.time() - t0, 2), cap(f"c_{tag}.png", w))
    else:
        w = world(); print(cap(f"c_{mode}.png", w))
