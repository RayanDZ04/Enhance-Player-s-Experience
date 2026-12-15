"""Minimal Unreal MCP (Streamable HTTP) client.
Usage:
  python ue.py list                       -> list toolsets
  python ue.py describe <Toolset> [...]   -> describe toolsets
  python ue.py tools <Tool> [...]         -> describe tools
  python ue.py call <Tool> '<json args>'  -> call a tool (args may be @file.json)
  python ue.py raw <method> '<json>'      -> raw JSON-RPC
"""
import json, sys, urllib.request, os, itertools

URL = os.environ.get("UE_MCP", "http://127.0.0.1:8000/mcp")
SESSION_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".ue_session")
_ids = itertools.count(1)


def _post(payload, session=None):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(URL, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/json, text/event-stream")
    req.add_header("Origin", "http://127.0.0.1")
    if session:
        req.add_header("Mcp-Session-Id", session)
    with urllib.request.urlopen(req, timeout=600) as r:
        sid = r.headers.get("Mcp-Session-Id")
        ctype = r.headers.get("Content-Type", "")
        body = r.read().decode("utf-8", "replace")
    if "text/event-stream" in ctype:
        result = None
        for line in body.splitlines():
            if line.startswith("data:"):
                try:
                    msg = json.loads(line[5:].strip())
                except Exception:
                    continue
                if "id" in msg and ("result" in msg or "error" in msg):
                    result = msg
        return sid, result
    return sid, (json.loads(body) if body.strip() else None)


def session():
    if os.path.exists(SESSION_FILE):
        return open(SESSION_FILE).read().strip() or None
    return new_session()


def new_session():
    sid, res = _post({"jsonrpc": "2.0", "id": next(_ids), "method": "initialize",
                      "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                                 "clientInfo": {"name": "ue-client", "version": "1.0"}}})
    try:
        _post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    except Exception:
        pass
    open(SESSION_FILE, "w").write(sid or "")
    return sid


def rpc(method, params=None, retry=True):
    sid = session()
    try:
        _, res = _post({"jsonrpc": "2.0", "id": next(_ids), "method": method, "params": params or {}}, sid)
    except urllib.error.HTTPError as e:
        if retry and e.code in (400, 404):
            if os.path.exists(SESSION_FILE):
                os.remove(SESSION_FILE)
            return rpc(method, params, False)
        raise
    return res


def call(name, args):
    import time
    for _ in range(90):
        res = rpc("tools/call", {"name": name, "arguments": args})
        txt = json.dumps(res, ensure_ascii=False) if res else ""
        if "running a slow task" in txt:
            time.sleep(10); continue
        return res
    return res


def show(res):
    if res is None:
        print("(no response)")
        return
    if "error" in res:
        print("ERROR", json.dumps(res["error"], indent=1, ensure_ascii=False))
        return
    r = res.get("result", res)
    if isinstance(r, dict) and "content" in r:
        if r.get("isError"):
            print("TOOL_ERROR")
        for c in r["content"]:
            if c.get("type") == "text":
                t = c["text"]
                try:
                    print(json.dumps(json.loads(t), indent=1, ensure_ascii=False))
                except Exception:
                    print(t)
            elif c.get("type") == "image":
                import base64
                out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shot.png")
                open(out, "wb").write(base64.b64decode(c["data"]))
                print("IMAGE ->", out)
            else:
                print(json.dumps(c)[:2000])
        if r.get("structuredContent") and not r.get("content"):
            print(json.dumps(r["structuredContent"], indent=1, ensure_ascii=False)[:20000])
    else:
        print(json.dumps(r, indent=1, ensure_ascii=False))


def load_arg(a):
    if a.startswith("@"):
        return json.load(open(a[1:], encoding="utf-8"))
    return json.loads(a)



def ts(toolset, tool, args=None):
    return call("call_tool", {"toolset_name": toolset, "tool_name": tool, "arguments": args or {}})


PY = "editor_toolset.toolsets.python_scripting.PythonScriptingTools"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1]
    if cmd == "init":
        print(new_session())
    elif cmd == "tools/list":
        show(rpc("tools/list"))
    elif cmd == "list":
        show(call("list_toolsets", {}))
    elif cmd == "describe":
        show(call("describe_toolsets", {"toolset_names": sys.argv[2:]}))
    elif cmd == "tools":
        show(call("describe_tools", {"tool_names": sys.argv[2:]}))
    elif cmd == "call":
        args = load_arg(sys.argv[3]) if len(sys.argv) > 3 else {}
        show(call("call_tool", {"tool_name": sys.argv[2], "arguments": args}))
    elif cmd == "direct":
        args = load_arg(sys.argv[3]) if len(sys.argv) > 3 else {}
        show(call(sys.argv[2], args))
    elif cmd == "ts":
        show(ts(sys.argv[2], sys.argv[3], load_arg(sys.argv[4]) if len(sys.argv) > 4 else {}))
    elif cmd == "sym":
        show(ts(PY, "get_symbol", {"name": sys.argv[2]}))
    elif cmd == "search":
        show(ts(PY, "search_symbols", {"pattern": sys.argv[2], "match": (sys.argv[3] if len(sys.argv)>3 else "NAME"), "max_results": 60}))
    elif cmd == "py":
        code = open(sys.argv[2], encoding="utf-8").read() if sys.argv[2] != "-" else sys.stdin.read()
        show(ts(PY, "execute_python", {"script": {"content": code, "language": "Python"}}))
    elif cmd == "raw":
        show(rpc(sys.argv[2], load_arg(sys.argv[3]) if len(sys.argv) > 3 else {}))

