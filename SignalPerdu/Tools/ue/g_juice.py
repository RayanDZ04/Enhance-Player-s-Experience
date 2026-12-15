import sys; sys.path.insert(0, '.')
from bp import *
BPD = "/Game/Signal/Blueprints"; LB = f"{BPD}/BP_LightBurst.BP_LightBurst"; J = f"{BPD}/BP_Juice.BP_Juice"
MPC = '"/Game/Signal/Feedback/MPC_Feedback.MPC_Feedback"'
HUDC = "/Game/Signal/UI/WBP_SignalHUD"; BPFL = "/Game/Signal/Blueprints/BPFL_Signal"
S = lambda n: f'"/Game/Signal/Audio/{n}.{n}"'
SH = lambda n: f'"/Game/Signal/Feedback/{n}.{n}_C"'
for v in ("Age", "Life", "Size", "Peak"): var(LB, v, "float")
rv(ue.ts(BT,"AddFunctionGraph",{"blueprint":{"refPath":LB},"graphName":"Init"}))
write(LB, '''
(fn Init
  (params (Col :type "LinearColor Structure") (Size :type "Float") (Life :type "Float") (Peak :type "Float"))
  (set `self.Size` Size) (set `self.Life` (`KismetMathLibrary.FMax` Life 0.05)) (set `self.Peak` Peak) (set `self.Age` 0.0)
  (`LightComponent.SetLightColor` :`self` (`self.Light`) :`NewLightColor` Col :`bSRGB` true)
  (bind mid (`PrimitiveComponent.CreateDynamicMaterialInstance` :`self` (`self.Orb`) :`ElementIndex` 0 :`SourceMaterial` null :`OptionalName` "None"))
  (`MaterialInstanceDynamic.SetVectorParameterValue` :`self` mid :`ParameterName` "Color" :`Value` Col)
  (`MaterialInstanceDynamic.SetScalarParameterValue` :`self` mid :`ParameterName` "Intensity" :`Value` 40.0)
  (`LightComponent.SetIntensity` :`self` (`self.Light`) :`NewIntensity` Peak))
(event `self.ReceiveTick` (params (DeltaSeconds))
  (set `self.Age` (+ (`self.Age`) DeltaSeconds))
  (bind a (`KismetMathLibrary.FClamp` (/ (`self.Age`) (`self.Life`)) 0.0 1.0))
  (bind k (* (* (/ (`self.Size`) 100.0) 0.4) (* (- 1.0 a) (+ 0.4 (* a 2.0)))))
  (`SceneComponent.SetRelativeScale3D` :`self` (`self.Orb`) :`NewScale3D` (`KismetMathLibrary.MakeVector` k k k))
  (`LightComponent.SetIntensity` :`self` (`self.Light`) :`NewIntensity` (* (`self.Peak`) (* (- 1.0 a) (- 1.0 a))))
  (if (>= a 1.0) (`self.K2_DestroyActor`)))
''')
compile(LB)


# ---------------- BP_Juice
import itertools
cnt = itertools.count()
def mc(r, g, b, a=1.0): return f'(`KismetMathLibrary.MakeColor` {r} {g} {b} {a})'
def vec(x, y, z): return f'(`KismetMathLibrary.MakeVector` {x} {y} {z})'
def burst(loc, col, size, life, peak):
    n = next(cnt)
    return (f'(bind bb{n} (`|SpawnActorFromClass` "{BPD}/BP_LightBurst.BP_LightBurst_C" (`KismetMathLibrary.MakeTransform` {loc} (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0) {vec(1.0,1.0,1.0)}) "AlwaysSpawn" "OverrideRootScale" null))\n'
            f'  (`{BPD}/BP_LightBurst.Init` :`self` bb{n} :`Col` {col} :`Size` {size} :`Life` {life} :`Peak` {peak})')
def setp(name, v): return f'(`KismetMaterialLibrary.SetScalarParameterValue` {MPC} "{name}" {v})'
def punch(shake, scale=1.0): return f'(`PlayerCameraManager.StartCameraShake` :`self` (`GameplayStatics.GetPlayerCameraManager` 0) :`ShakeClass` {SH(shake)} :`Scale` {scale})'
def snd(n, p=1.0, v=1.0): return f'(`GameplayStatics.PlaySound2D` {S(n)} {v} {p})'
CY, RD = mc(0.1, 0.7, 1.0), mc(1.0, 0.1, 0.05)
for v in ("ComboTime", "Score", "Psy", "Shock", "Zoom", "Glitch", "Flash", "Chroma", "StopTime", "ComboPunch", "Hue"): var(J, v, "float")
var(J, "Combo", "Integer")
for fn in ("Shot", "Impact", "Hit", "Kill", "Hurt"): rv(ue.ts(BT, "AddFunctionGraph", {"blueprint": {"refPath": J}, "graphName": fn}))
dsl = f'''
(fn Shot
  (params (Proj :type "Actor Object Reference"))
  (bind mine (`Pawn.IsPlayerControlled` (`Actor.GetInstigator` Proj)))
  (bind col (`KismetMathLibrary.SelectColor` :`A` {mc(0.1,0.7,1.0)} :`B` {mc(1.0,0.1,0.05)} :`bPickA` mine))
  (bind bm (`Actor.GetComponentsByTag` :`self` Proj :`ComponentClass` "/Script/Engine.StaticMeshComponent" :`Tag` "Beam"))
  (for c bm
    (bind (smc ok) (cast `StaticMeshComponent` c :!pure true))
    (if ok
      (bind mid (`PrimitiveComponent.CreateDynamicMaterialInstance` :`self` smc :`ElementIndex` 0 :`SourceMaterial` null :`OptionalName` "None"))
      (`MaterialInstanceDynamic.SetVectorParameterValue` :`self` mid :`ParameterName` "Color" :`Value` col)))
  {burst('(`Actor.K2_GetActorLocation` Proj)', mc(1.0,0.85,0.5), 120.0, 0.12, 30000.0)}
  (if mine
    {punch("CS_Shot")}
    {setp("Zoom", 0.3)}
    {setp("Chroma", 0.03)}
    (set `self.Flash` 0.28)
    (`KismetMaterialLibrary.SetVectorParameterValue` {MPC} "FlashColor" {mc(0.5,0.85,1.0)})
    {snd("S_Whoosh", 1.6, 0.7)}))
(fn Impact
  (params (Proj :type "Actor Object Reference") (Loc :type "Vector Structure") (Target :type "Actor Object Reference"))
  (bind mine (`Pawn.IsPlayerControlled` (`Actor.GetInstigator` Proj)))
  (bind col (`KismetMathLibrary.SelectColor` :`A` {mc(0.2,0.8,1.0)} :`B` {mc(1.0,0.15,0.05)} :`bPickA` mine))
  (bind bm2 (`Actor.GetComponentsByTag` :`self` Proj :`ComponentClass` "/Script/Engine.SceneComponent" :`Tag` "Beam"))
  (for c2 bm2
    (bind (sc2 ok2) (cast `SceneComponent` c2 :!pure true))
    (if ok2 (`SceneComponent.SetVisibility` :`self` sc2 :`bNewVisibility` false :`bPropagateToChildren` false)))
  {burst('Loc', 'col', 300.0, 0.4, 70000.0)}
  {burst('Loc', mc(1.0,1.0,1.0), 110.0, 0.14, 90000.0)}
  (bind (ch isch) (cast `Character` Target :!pure true))
  (if (and mine isch)
    (if (not (`Pawn.IsPlayerControlled` ch))
      (`self.Hit`))))
(fn Hit
  (set `self.Combo` (+ (`self.Combo`) 1))
  (set `self.ComboTime` 3.5)
  (set `self.ComboPunch` 1.0)
  (set `self.Score` (+ (`self.Score`) (* 10.0 (`KismetMathLibrary.Conv_IntToDouble` (`self.Combo`)))))
  {punch("CS_Hit")}
  (set `self.Flash` 0.2)
  (`KismetMaterialLibrary.SetVectorParameterValue` {MPC} "FlashColor" {mc(1.0,1.0,1.0)})
  {setp("Chroma", 0.05)}
  {setp("Shock", 0.0)}
  (set `self.Shock` 0.0)
  {snd("S_Chime", "(+ 1.0 (* 0.06 (`KismetMathLibrary.Conv_IntToDouble` (`self.Combo`))))", 0.9)})
(fn Kill
  (params (Loc :type "Vector Structure"))
  (set `self.Combo` (+ (`self.Combo`) 2))
  (set `self.ComboTime` 4.0)
  (set `self.ComboPunch` 1.0)
  (set `self.Score` (+ (`self.Score`) (* 100.0 (`KismetMathLibrary.Conv_IntToDouble` (`self.Combo`)))))
  {burst('Loc', mc(1.0,0.5,0.1), 520.0, 0.7, 150000.0)}
  {burst('Loc', mc(1.0,1.0,0.9), 200.0, 0.25, 200000.0)}
  {punch("CS_Kill")}
  (set `self.Flash` 0.5)
  (`KismetMaterialLibrary.SetVectorParameterValue` {MPC} "FlashColor" {mc(1.0,0.75,0.2)})
  (set `self.Shock` 0.0)
  (set `self.Glitch` 1.0)
  (set `self.Zoom` 0.55)
  (set `self.Chroma` 0.09)
  (set `self.Hue` (+ (`self.Hue`) 1.2))
  (set `self.StopTime` 0.1)
  {snd("S_Win", 1.2, 0.8)}
  (bind hud ({BPFL}.Hud))
  (`{HUDC}.ShowMessage` :`self` hud :`Msg` (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` "ELIMINE  x" (`KismetStringLibrary.Conv_IntToString` (`self.Combo`)))) :`Sub` "continue, ne t'arrete pas" :`Col` {mc(1.0,0.62,0.15)}))
(fn Hurt
  (params (Dmg :type "Float"))
  (set `self.Combo` 0)
  (set `self.Flash` 0.6)
  (`KismetMaterialLibrary.SetVectorParameterValue` {MPC} "FlashColor" {mc(1.0,0.05,0.03)})
  (set `self.Glitch` 0.8)
  (set `self.Chroma` 0.07)
  {punch("CS_Error")}
  {snd("S_Buzz", 0.8, 0.9)})
(event `self.ReceiveBeginPlay`
  (set `self.Shock` 1.0)
  (`KismetSystemLibrary.Delay` 11.0)
  (bind hud ({BPFL}.Hud))
  (`{HUDC}.ShowMessage` :`self` hud :`Msg` "REGLES" :`Sub` "CLIC = laser  -  ESPACE x2 = double saut  -  combos = score  -  suis la lumiere" :`Col` {mc(0.3,0.9,1.0)}))
(event `self.ReceiveTick` (params (DeltaSeconds))
  (set `self.ComboTime` (- (`self.ComboTime`) DeltaSeconds))
  (if (<= (`self.ComboTime`) 0.0) (set `self.Combo` 0))
  (bind target (* 0.85 (`KismetMathLibrary.FClamp` (/ (`KismetMathLibrary.Conv_IntToDouble` (`self.Combo`)) 12.0) 0.0 1.0)))
  (set `self.Psy` (`KismetMathLibrary.FInterpTo` :`Current` (`self.Psy`) :`Target` target :`DeltaTime` DeltaSeconds :`InterpSpeed` 2.0))
  (set `self.Flash` (`KismetMathLibrary.FMax` (- (`self.Flash`) (* DeltaSeconds 2.6)) 0.0))
  (set `self.Chroma` (`KismetMathLibrary.FMax` (- (`self.Chroma`) (* DeltaSeconds 0.2)) 0.0))
  (set `self.Zoom` (`KismetMathLibrary.FMax` (- (`self.Zoom`) (* DeltaSeconds 1.4)) 0.0))
  (set `self.Glitch` (`KismetMathLibrary.FMax` (- (`self.Glitch`) (* DeltaSeconds 2.5)) 0.0))
  (set `self.Hue` (`KismetMathLibrary.FInterpTo` :`Current` (`self.Hue`) :`Target` 0.0 :`DeltaTime` DeltaSeconds :`InterpSpeed` 1.5))
  (set `self.Shock` (`KismetMathLibrary.FMin` (+ (`self.Shock`) (* DeltaSeconds 1.4)) 1.0))
  (set `self.ComboPunch` (`KismetMathLibrary.FMax` (- (`self.ComboPunch`) (* DeltaSeconds 3.0)) 0.0))
  {setp("FlashAmount", "(`self.Flash`)")}
  {setp("Chroma", "(`self.Chroma`)")}
  {setp("Psy", "(`self.Psy`)")}
  {setp("Shock", "(`self.Shock`)")}
  {setp("Hue", "(`self.Hue`)")}
  {setp("Zoom", "(`self.Zoom`)")}
  {setp("Glitch", "(`self.Glitch`)")}
  (if (> (`self.StopTime`) 0.0)
    (set `self.StopTime` (- (`self.StopTime`) (/ DeltaSeconds 0.12)))
    (`GameplayStatics.SetGlobalTimeDilation` :`TimeDilation` 0.12)
    (else (`GameplayStatics.SetGlobalTimeDilation` :`TimeDilation` 1.0)))
  (bind hud ({BPFL}.Hud))
  (`TextBlock.SetText` :`self` (`{HUDC}.ComboText` hud) :`InText` (`KismetTextLibrary.Conv_StringToText` (select `bool` (> (`self.Combo`) 1) :`true` (`KismetStringLibrary.Concat_StrStr` "COMBO x" (`KismetStringLibrary.Conv_IntToString` (`self.Combo`))) :`false` "")))
  (`Widget.SetRenderScale` :`self` (`{HUDC}.ComboText` hud) :`Scale` (`KismetMathLibrary.MakeVector2D` (+ 1.0 (* (`self.ComboPunch`) 0.8)) (+ 1.0 (* (`self.ComboPunch`) 0.8))))
  (`TextBlock.SetText` :`self` (`{HUDC}.ScoreText` hud) :`InText` (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` "SCORE " (`KismetStringLibrary.Conv_IntToString` (`KismetMathLibrary.FTrunc` (`self.Score`))))))
  (bind npcs (`GameplayStatics.GetAllActorsOfClass` :`ActorClass` "/Game/Variant_Shooter/Blueprints/AI/BP_ShooterNPC.BP_ShooterNPC_C"))
  (bind t (`KismetSystemLibrary.GetGameTimeInSeconds`))
  (for (npc i) npcs
    (if (not (`Actor.ActorHasTag` npc "Dead"))
      (bind (chr okc) (cast `Character` npc :!pure true))
      (if okc
        (`Pawn.AddMovementInput` :`self` chr :`WorldDirection` (`KismetMathLibrary.GetRightVector` (`Actor.K2_GetActorRotation` npc)) :`ScaleValue` (* 0.45 (`KismetMathLibrary.Sin` (+ (* t 1.7) (`KismetMathLibrary.Conv_IntToDouble` (* i 2))))) :`bForce` false)
        (if (< (`KismetMathLibrary.RandomFloat`) (* DeltaSeconds 0.3)) (`Character.Jump` chr))))))
'''
open("juice.dsl", "w").write(dsl)
print(write(J, dsl)); compile(J)
