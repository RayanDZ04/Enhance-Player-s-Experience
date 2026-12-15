import sys, json; sys.path.insert(0,'.')
from bp import *
compile("/Game/Signal/UI/WBP_SignalHUD.WBP_SignalHUD")
P="/Game/Variant_Shooter/Blueprints/Pickups/BP_ShooterPickup.BP_ShooterPickup"
o = rv(ue.ts(DSL,"Read",{"assetPath":P,"scope":""})); j=json.loads(o); r=j.get("returnValue",j); d=json.loads(r)["dsl"] if isinstance(r,str) else r["dsl"]
i=d.index("(fn `Spin`"); depth=0
for k in range(i,len(d)):
    if d[k]=="(": depth+=1
    elif d[k]==")":
        depth-=1
        if depth==0: break
fn=d[i:k+1].replace("`New Transform Scale`) false false","(* `New Transform Scale` 2.3)) false false")
write(P, fn); compile(P)
