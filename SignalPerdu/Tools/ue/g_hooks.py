import sys, json; sys.path.insert(0, '.')
from bp import *
JC = "/Game/Signal/Blueprints/BP_Juice"
J = f'(`GameplayStatics.GetActorOfClass` :`ActorClass` "{JC}.BP_Juice_C")'
def getdsl(p):
    o = rv(ue.ts(DSL, "Read", {"assetPath": p, "scope": ""}))
    j = json.loads(o); r = j.get("returnValue", j)
    return json.loads(r)["dsl"] if isinstance(r, str) else r["dsl"]
def block(d, head):
    i = d.index(head); depth = 0
    for k in range(i, len(d)):
        if d[k] == "(": depth += 1
        elif d[k] == ")":
            depth -= 1
            if depth == 0: return i, k + 1
VS = "/Game/Variant_Shooter/Blueprints/"
# projectile base
P = VS + "Pickups/Projectiles/BP_ShooterProjectileBase.BP_ShooterProjectileBase"
d = getdsl(P)
i, k = block(d, "(event `self.ReceiveBeginPlay`")
bp_new = "(event `self.ReceiveBeginPlay`\n  (`PrimitiveComponent.IgnoreActorWhenMoving` (`self.CollisionComponent`) (`self.GetInstigator`) true)\n  (`" + JC + ".Shot` :`self` " + J + " :`Proj` self))"
i2, k2 = block(d, "(event `Process Hit`")
ph = d[i2:k2]
ph = ph.replace("  (`|ExecutionSequence`\n", "  (`|ExecutionSequence`\n    (:`then_9`\n      (`" + JC + ".Impact` :`self` " + J + " :`Proj` self :`Loc` `Hit Location` :`Target` `Hit Actor`))\n", 1)
new = bp_new + "\n\n" + ph
print(write(P, new)); compile(P)
# npc die
N = VS + "AI/BP_ShooterNPC.BP_ShooterNPC"
d = getdsl(N); i, k = block(d, "(event `Die`")
die = d[i:k].replace("(`self.On Death`)", "(`self.On Death`)\n      (`" + JC + ".Kill` :`self` " + J + " :`Loc` (`self.K2_GetActorLocation`))", 1)
print(write(N, die)); compile(N)
# player hurt
C = VS + "BP_ShooterCharacter.BP_ShooterCharacter"
d = getdsl(C); i, k = block(d, "(event `self.ReceiveAnyDamage`")
ev = d[i:k].replace("(bind _current_weapon (`self.Current Weapon`))", "(bind _current_weapon (`self.Current Weapon`))\n  (`" + JC + ".Hurt` :`self` " + J + " :`Dmg` Damage)", 1)
print(write(C, ev)); compile(C)
