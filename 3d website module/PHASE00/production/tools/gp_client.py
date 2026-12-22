"""Tiny Goal Planner MCP client for scripts and health checks (stdlib only).

usage (CLI):  python gp_client.py catalog <planner|sculta|hullyeah|bonedry|jolteon>
              python gp_client.py achieve request.json
Library:      with Planner() as gp: gp.achieve({...})
The gateway is launched with the four engine release folders prepended to PATH
(needed on Windows: the gateway's target/release lookup omits the .exe suffix).
"""
import json
import os
import subprocess
import sys
from pathlib import Path

STACK = Path(os.environ.get("STACK_REPOS", r"F:\3d-stack"))
GATEWAY = STACK / "sculta" / "examples" / "goal-planner" / "gateway.py"
OUTPUT = Path(os.environ.get("GOAL_PLANNER_OUTPUT", r"F:\mindpros\10_Cache\Goal_Planner"))
ENGINES = ("sculta", "hullyeah", "jolteon", "bonedry")


def engine_env():
    env = dict(os.environ)
    bins = [str(STACK / e / "target" / "release") for e in ENGINES]
    env["PATH"] = os.pathsep.join(bins + [env.get("PATH", "")])
    env["STACK_REPOS"] = str(STACK)
    return env


class Planner:
    def __init__(self, output=OUTPUT):
        Path(output).mkdir(parents=True, exist_ok=True)
        self.p = subprocess.Popen([sys.executable, str(GATEWAY), "--output", str(output)],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                                  encoding="utf-8", env=engine_env(), cwd=str(output))
        self.seq = 0
        self._request("initialize", {"protocolVersion": "2024-11-05", "capabilities": {},
                                     "clientInfo": {"name": "mindpros-gp-client", "version": "1"}})
        self._send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def _send(self, msg):
        self.p.stdin.write(json.dumps(msg, separators=(",", ":")) + "\n")
        self.p.stdin.flush()

    def _request(self, method, params):
        self.seq += 1
        self._send({"jsonrpc": "2.0", "id": self.seq, "method": method, "params": params})
        while line := self.p.stdout.readline():
            r = json.loads(line)
            if r.get("id") == self.seq:
                if "error" in r:
                    raise RuntimeError(str(r["error"]))
                return r["result"]
        raise RuntimeError("gateway closed the connection")

    def tools(self):
        return [t["name"] for t in self._request("tools/list", {})["tools"]]

    def achieve(self, request):
        """Return (ok, parsed_or_text)."""
        res = self._request("tools/call", {"name": "achieve", "arguments": request})
        text = "\n".join(b["text"] for b in res["content"] if b["type"] == "text")
        try:
            body = json.loads(text)
        except json.JSONDecodeError:
            body = text
        return (not res.get("isError")), body

    def close(self):
        self.p.stdin.close()
        try:
            self.p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.p.kill()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "tools"
    with Planner() as gp:
        if cmd == "tools":
            print(gp.tools())
        elif cmd == "catalog":
            ok, body = gp.achieve({"catalog": sys.argv[2]})
            print(json.dumps(body, indent=1) if not isinstance(body, str) else body)
        elif cmd == "achieve":
            ok, body = gp.achieve(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))
            print(json.dumps(body, indent=1) if not isinstance(body, str) else body)
            sys.exit(0 if ok else 1)
