import sys, json; sys.path.insert(0, '.')
from bp import *
parts = json.load(open("parts.json"))
BPD = "/Game/Signal/Blueprints"; D = f"{BPD}/BP_Dresser.BP_Dresser"
VS = "/Game/Variant_Shooter/Blueprints"
f = lambda v: f"{v:.3f}"
def part(owner, parent, p, fp, tp, mesh=None, socket=None):
    m = mesh or f"/Game/Signal/Meshes/{p['mesh']}.{p['mesh']}"
    L, R, S = p.get("loc", [0, 0, 0]), p.get("rot", [0, 0, 0]), p.get("scale", [1, 1, 1])
    return (f'(`self.Part` :`Owner` {owner} :`Parent` {parent} :`Socket` "{socket or p["bone"]}" :`Mesh` "{m}" '
            f':`Loc` (`KismetMathLibrary.MakeVector` {f(L[0])} {f(L[1])} {f(L[2])}) :`Rot` (`KismetMathLibrary.MakeRotator` {f(R[0])} {f(R[1])} {f(R[2])}) '
            f':`Scale` (`KismetMathLibrary.MakeVector` {f(S[0])} {f(S[1])} {f(S[2])}) :`Fp` {str(fp).lower()} :`Tp` {str(tp).lower()})')
npc = "\n  ".join(part("Npc", "(`Character.Mesh` ch)", p, False, False) for p in parts)
full = "\n  ".join(part("Pl", "(`Character.Mesh` pc)", p, False, True) for p in parts)
arms = "\n  ".join(part("Pl", "(`" + VS + "/BP_ShooterCharacter.FirstPersonMesh` pc)", p, True, False) for p in parts if p["tag"] == "arm")
def wpn(cls, mesh):
    z = {"loc": [0, 0, 0], "rot": [0, 0, 0], "scale": [1, 1, 1]}
    return f'''(bind (wc_{cls} ok_{cls}) (cast `{VS}/Pickups/Weapons/{cls}` W :!pure true))
  (if ok_{cls}
    {part("own", f"(`{VS}/Pickups/BP_ShooterWeaponBase.FP_Weapon` wb)", z, True, False, mesh, "None")}
    {part("own", f"(`{VS}/Pickups/BP_ShooterWeaponBase.TP_Weapon` wb)", z, False, True, mesh, "None")})'''
dsl = f'''
(fn Part
  (params (Owner :type "Actor Object Reference") (Parent :type "SceneComponent Object Reference") (Socket :type Name) (Mesh :type "StaticMesh Object Reference") (Loc :type "Vector Structure") (Rot :type "Rotator Structure") (Scale :type "Vector Structure") (Fp :type Boolean) (Tp :type Boolean))
  (bind bpart (`|SpawnActorFromClass` "{BPD}/BP_BodyPart.BP_BodyPart_C" (`KismetMathLibrary.MakeTransform` (`KismetMathLibrary.MakeVector` 0.0 0.0 0.0) (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0) (`KismetMathLibrary.MakeVector` 1.0 1.0 1.0)) "AlwaysSpawn" "OverrideRootScale" Owner))
  (`{BPD}/BP_BodyPart.Setup` :`self` bpart :`Parent` Parent :`Socket` Socket :`Mesh` Mesh :`Loc` Loc :`Rot` Rot :`Scale` Scale :`Fp` Fp :`Tp` Tp))
(fn DressNpc
  (params (Npc :type "Actor Object Reference"))
  (bind ch (cast `Character` Npc))
  (`SceneComponent.SetHiddenInGame` :`self` (`Character.Mesh` ch) :`NewHidden` true :`bPropagateToChildren` false)
  {npc})
(fn DressPlayer
  (params (Pl :type "Actor Object Reference"))
  (bind pc (cast `{VS}/BP_ShooterCharacter` Pl))
  (`SceneComponent.SetHiddenInGame` :`self` (`{VS}/BP_ShooterCharacter.FirstPersonMesh` pc) :`NewHidden` true :`bPropagateToChildren` false)
  {arms}
  (`SceneComponent.SetHiddenInGame` :`self` (`Character.Mesh` pc) :`NewHidden` true :`bPropagateToChildren` false)
  {full})
(fn DressPickup
  (params (P :type "Actor Object Reference"))
  (bind pk (cast `{VS}/Pickups/BP_ShooterPickup` P))
  (bind (dt rn) (break `DataTableRowHandle` (`{VS}/Pickups/BP_ShooterPickup.Weapon Type` pk)))
  (bind nm (`KismetStringLibrary.Conv_NameToString` rn))
  (if (`KismetStringLibrary.Contains` nm "Pistol" true false)
    (`StaticMeshComponent.SetStaticMesh` :`self` (`{VS}/Pickups/BP_ShooterPickup.StaticMesh` pk) :`NewMesh` "/Game/Signal/Meshes/SM_Gun_Pistol.SM_Gun_Pistol"))
  (if (`KismetStringLibrary.Contains` nm "Rifle" true false)
    (`StaticMeshComponent.SetStaticMesh` :`self` (`{VS}/Pickups/BP_ShooterPickup.StaticMesh` pk) :`NewMesh` "/Game/Signal/Meshes/SM_Gun_Rifle.SM_Gun_Rifle"))
  (if (`KismetStringLibrary.Contains` nm "Grenade" true false)
    (`StaticMeshComponent.SetStaticMesh` :`self` (`{VS}/Pickups/BP_ShooterPickup.StaticMesh` pk) :`NewMesh` "/Game/Signal/Meshes/SM_Gun_Launcher.SM_Gun_Launcher")))
(fn DressWeapon
  (params (W :type "Actor Object Reference"))
  (bind wb (cast `{VS}/Pickups/BP_ShooterWeaponBase` W))
  (bind own (`Actor.GetOwner` W))
  (`SceneComponent.SetHiddenInGame` :`self` (`{VS}/Pickups/BP_ShooterWeaponBase.FP_Weapon` wb) :`NewHidden` true :`bPropagateToChildren` false)
  (`SceneComponent.SetHiddenInGame` :`self` (`{VS}/Pickups/BP_ShooterWeaponBase.TP_Weapon` wb) :`NewHidden` true :`bPropagateToChildren` false)
  {wpn("BP_ShooterWeapon_Pistol", "/Game/Signal/Meshes/SM_Gun_Pistol.SM_Gun_Pistol")}
  {wpn("BP_ShooterWeapon_Rifle", "/Game/Signal/Meshes/SM_Gun_Rifle.SM_Gun_Rifle")}
  {wpn("BP_ShooterWeapon_GrenadeLauncher", "/Game/Signal/Meshes/SM_Gun_Launcher.SM_Gun_Launcher")})
(fn ScanAll
  (bind pks (`GameplayStatics.GetAllActorsOfClass` :`ActorClass` "{VS}/Pickups/BP_ShooterPickup.BP_ShooterPickup_C"))
  (for a pks (`self.DressPickup` a))
  (bind npcs (`GameplayStatics.GetAllActorsOfClass` :`ActorClass` "{VS}/AI/BP_ShooterNPC.BP_ShooterNPC_C"))
  (for a npcs
    (if (not (`KismetArrayLibrary.Array_Contains` (`self.Done`) a))
      (`KismetArrayLibrary.Array_Add` (`self.Done`) a)
      (`self.DressNpc` a)))
  (bind pls (`GameplayStatics.GetAllActorsOfClass` :`ActorClass` "{VS}/BP_ShooterCharacter.BP_ShooterCharacter_C"))
  (for a pls
    (bind (pw okp) (cast `Pawn` a :!pure true))
    (if (and (not (`KismetArrayLibrary.Array_Contains` (`self.Done`) a)) (and okp (`Pawn.IsPlayerControlled` pw)))
      (`KismetArrayLibrary.Array_Add` (`self.Done`) a)
      (`self.DressPlayer` a)))
  (bind ws (`GameplayStatics.GetAllActorsOfClass` :`ActorClass` "{VS}/Pickups/BP_ShooterWeaponBase.BP_ShooterWeaponBase_C"))
  (for a ws
    (if (not (`KismetArrayLibrary.Array_Contains` (`self.Done`) a))
      (`KismetArrayLibrary.Array_Add` (`self.Done`) a)
      (`self.DressWeapon` a))))
(event `self.ReceiveTick` (params (DeltaSeconds))
  (set `self.Acc` (+ (`self.Acc`) DeltaSeconds))
  (if (> (`self.Acc`) 0.25)
    (set `self.Acc` 0.0)
    (`self.ScanAll`)))
'''
open("dresser.dsl", "w").write(dsl)
print(len(dsl))
