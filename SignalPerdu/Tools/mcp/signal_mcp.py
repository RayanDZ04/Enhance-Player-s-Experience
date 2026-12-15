#!/usr/bin/env python
"""MCP perso « signal-tools » (stdio, stdlib uniquement) : pont rapide vers l'éditeur UE 5.9 ouvert.
Outils : ue_run_python, ue_check (stop PIE + compile tous les BP), ue_pie, ue_errors, ue_tour (PIE + captures)."""
import json, os, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); UE = os.path.join(HERE, "..", "ue")
LOG = os.path.join(HERE, "..", "..", "Sprint3", "Saved", "Logs", "Sprint3.log")
def run(args, timeout=280):
    r = subprocess.run([sys.executable, os.path.join(UE, "ue.py")] + args, capture_output=True, text=True, timeout=timeout, cwd=UE)
    return (r.stdout + r.stderr).strip()[-6000:]
def pie(a):
    return run(["ts", "EditorToolset.EditorAppToolset", "StartPIE" if a == "start" else "StopPIE", "{}"])
def t_python(code):
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f: f.write(code)
    return run(["py", f.name])
def t_check(_):
    pie("stop"); time.sleep(4); return run(["py", os.path.join(UE, "p_bpchk.py")])
def t_pie(a): return pie(a.get("action", "stop"))
def t_errors(a):
    n = int(a.get("lines", 20)); out = []
    try:
        for l in open(LOG, encoding="utf-8", errors="ignore"):
            if "PIE: Error" in l or "Error: Blueprint" in l or "LogMaterial: Error" in l or "Shader" in l and "rror" in l: out.append(l.strip()[:300])
    except OSError as e: return str(e)
    return "\n".join(out[-n:]) or "aucune erreur dans le log"
def t_tour(_): return run(["py", "-"]) if False else subprocess.run([sys.executable, os.path.join(UE, "tour_fire.py")], capture_output=True, text=True, cwd=UE, timeout=280).stdout[-3000:]
TOOLS = {
 "ue_run_python": (t_python, "Exécute du Python dans l'éditeur UE (module unreal).", {"code": {"type": "string"}}, ["code"]),
 "ue_check": (t_check, "Arrête PIE puis compile tous les Blueprints du projet.", {}, []),
 "ue_pie": (t_pie, "Démarre/arrête PIE.", {"action": {"type": "string", "enum": ["start", "stop"]}}, ["action"]),
 "ue_errors": (t_errors, "Dernières erreurs PIE/Blueprint/matériau du log.", {"lines": {"type": "integer"}}, []),
 "ue_tour": (t_tour, "Lance PIE, tire, capture des images (w_*.png dans Tools/ue).", {}, []),
}
def reply(i, res=None, err=None):
    m = {"jsonrpc": "2.0", "id": i}; m.update({"error": err} if err else {"result": res})
    sys.stdout.write(json.dumps(m) + "\n"); sys.stdout.flush()
for line in sys.stdin:
    try: q = json.loads(line)
    except ValueError: continue
    m, i = q.get("method"), q.get("id")
    if m == "initialize": reply(i, {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "signal-tools", "version": "1.0"}})
    elif m == "tools/list": reply(i, {"tools": [{"name": k, "description": d, "inputSchema": {"type": "object", "properties": p, "required": r}} for k, (_, d, p, r) in TOOLS.items()]})
    elif m == "tools/call":
        n = q["params"]["name"]; a = q["params"].get("arguments", {})
        try: txt = TOOLS[n][0](a["code"] if n == "ue_run_python" else a)
        except Exception as e: txt = f"erreur: {e}"
        reply(i, {"content": [{"type": "text", "text": str(txt)}]})
    elif i is not None: reply(i, err={"code": -32601, "message": "inconnu"})
