"""Tiny MCP stdio client for pixel-art-mcp (one server per script run)."""
import subprocess, json, os, threading, queue, sys
SERVER=os.path.expanduser("~/.npm/_npx/31841428cc327340/node_modules/.bin/pixel-art-mcp")
class Client:
    def __init__(self, root, out="out"):
        self.p=subprocess.Popen(["node",SERVER,"--root",root,"--output-dir",out],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,bufsize=1)
        self.q=queue.Queue(); self.n=0
        threading.Thread(target=lambda:[self.q.put(l) for l in self.p.stdout],daemon=True).start()
        r=self.rpc("initialize",{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"claude-code-session","version":"0"}})
        self.instructions=r["result"].get("instructions","")
        self.p.stdin.write(json.dumps({"jsonrpc":"2.0","method":"notifications/initialized"})+"\n"); self.p.stdin.flush()
    def rpc(self,method,params):
        self.n+=1
        self.p.stdin.write(json.dumps({"jsonrpc":"2.0","id":self.n,"method":method,"params":params})+"\n"); self.p.stdin.flush()
        while True:
            m=json.loads(self.q.get(timeout=60))
            if m.get("id")==self.n: return m
    def tools(self): return self.rpc("tools/list",{})["result"]["tools"]
    def call(self,_tool,**args):
        r=self.rpc("tools/call",{"name":_tool,"arguments":args})
        if "error" in r: return {"error":r["error"]["message"]}
        res=r["result"]; out={"text":[],"images":[]}
        for c in res.get("content",[]):
            if c["type"]=="text": out["text"].append(c["text"])
            elif c["type"]=="image": out["images"].append(c["data"])
        out["isError"]=res.get("isError",False); return out
    def close(self): self.p.terminate()
