import sys, time; sys.path.insert(0, '.')
import ue, cap
from play import py, HDR
ue.ts("EditorToolset.EditorAppToolset", "StopPIE", {}); time.sleep(1)
ue.ts("EditorToolset.EditorAppToolset", "StartPIE", {}); time.sleep(12)
W = cap.world()
spots = {"quai": (300, 0, 110, 0, 0), "quai2": (1100, 300, 110, 0, 150), "arena": (2150, 0, 110, 0, 0), "arena2": (3000, -1000, 110, 0, 40), "cor": (4600, 0, 110, 0, 0), "vent": (1500, -900, 110, 0, -90), "room": (6450, 0, 110, 0, 0), "exit": (8800, 0, 110, 0, 0)}
for k, (x, y, z, p, yw) in spots.items():
    py(HDR + f"pawn.set_actor_location(unreal.Vector({x},{y},{z}), False, True)\npc.set_control_rotation(unreal.Rotator(0,{p},{yw}))\n'ok'")
    time.sleep(1.6); print(k, cap.cap(f"t_{k}.png", W))
ue.ts("EditorToolset.EditorAppToolset", "StopPIE", {})
