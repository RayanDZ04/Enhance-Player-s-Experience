import sys, time; sys.path.insert(0, '.')
import ue, cap
from play import py, HDR
ue.ts("EditorToolset.EditorAppToolset", "StopPIE", {}); time.sleep(1)
ue.ts("EditorToolset.EditorAppToolset", "StartPIE", {}); time.sleep(12)
W = cap.world()
py(HDR + "pawn.set_actor_location(unreal.Vector(650,0,110), False, True)\npc.set_control_rotation(unreal.Rotator(0,0,0))\n'ok'"); time.sleep(2)
print(py(HDR + "w=pawn.get_editor_property('current_weapon')\nr=str(w)\nif w: w.call_method('Start Firing')\nr"))
for i in range(3):
    time.sleep(0.25); print(cap.cap(f"w_{i}.png", W))
py(HDR + "pawn.set_actor_location(unreal.Vector(3000,0,110), False, True)\npc.set_control_rotation(unreal.Rotator(0,0,180))\n'ok'")
time.sleep(1.5)
for i in range(3, 6):
    time.sleep(0.4); print(cap.cap(f"w_{i}.png", W))
    
ue.ts("EditorToolset.EditorAppToolset", "StopPIE", {})
