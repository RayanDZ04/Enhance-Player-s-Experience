import sys, time, json; sys.path.insert(0, '.')
import ue, cap
def py(code):
    r = ue.ts(ue.PY, "execute_python", {"script": {"content": code, "language": "Python"}})
    return "".join(c.get("text", "") for c in r["result"].get("content", []))[:400]
HDR = '''
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
door = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_class().get_name() == "BP_SignalDoor_C"][0]
ems = {a.get_editor_property("EmitterID"): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_class().get_name() == "BP_SignalEmitter_C"}
'''
def hit(i): return py(HDR + f"door.call_method('TryEmitter', args=(ems[{i}],))\n'hit {i} step='+str(door.get_editor_property('Step'))")
