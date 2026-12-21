#!/usr/bin/env python3
"""Minimal Loon MCP client + CLI helpers.

Config comes from /var/minis/mcp-servers/servers.json (entry "loon"):
url + headers. Seeded values may be $$ENV / $ENV / ${ENV}; they are expanded
from the shell environment. Never hard-code the bearer token in a skill.

Usage:
  loonmcp.py status
  loonmcp.py tools [substring]
  loonmcp.py call <tool> ['{"k": "v"}']      (or - to read JSON from stdin)
  loonmcp.py profile [--out FILE] [--name NAME]
  loonmcp.py validate-profile FILE
  loonmcp.py log [--name NAME] [--tail] [--out FILE]
  loonmcp.py push-profile FILE [--name NAME]  (secret gist + loon_profile_import)
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

SERVERS = "/var/minis/mcp-servers/servers.json"
SERVER_NAME = "loon"


class LoonError(RuntimeError):
    pass


def _expand(value):
    def rep(m):
        return os.environ.get(m.group(1), "")
    return re.sub(r"\$\$?\{?([A-Za-z_][A-Za-z0-9_]*)\}?", rep, value)


def load_config(name=SERVER_NAME):
    with open(SERVERS, encoding="utf-8") as f:
        servers = json.load(f).get("mcpServers", {})
    if name not in servers:
        raise LoonError(
            "MCP server %r is not configured in %s. Add it with:\n"
            "  minis-mcp-cli add --name %s --url http://127.0.0.1:9270/mcp "
            '--header "Authorization: Bearer <key>"' % (name, SERVERS, name)
        )
    s = servers[name]
    if not s.get("url"):
        raise LoonError("server %r has no url (stdio server?)" % name)
    headers = {k: _expand(v) for k, v in (s.get("headers") or {}).items()}
    return s["url"], headers


def _post(url, headers, payload, session_id=None, timeout=180):
    body = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=body, method="POST")
    h = dict(headers)
    h.update({
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    })
    if session_id:
        h["Mcp-Session-Id"] = session_id
    for k, v in h.items():
        req.add_header(k, v)
    try:
        r = urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        detail = e.read()[:300].decode("utf-8", "ignore")
        raise LoonError("HTTP %s from %s: %s" % (e.code, url, detail))
    return r, r.read().decode("utf-8", "ignore")


def _parse_body(raw):
    raw = raw.strip()
    if not raw:
        return {}
    if raw.startswith("data:") or "\ndata:" in raw:  # SSE framing
        out = None
        for line in raw.splitlines():
            if line.startswith("data:"):
                chunk = line[5:].strip()
                if chunk and chunk != "[DONE]":
                    out = json.loads(chunk)
        return out or {}
    return json.loads(raw)


class Client:
    def __init__(self, name=SERVER_NAME):
        self.url, self.headers = load_config(name)
        self.session = None

    def initialize(self):
        r, raw = _post(self.url, self.headers, {
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "minis-loon-skill", "version": "1.0"},
            },
        })
        self.session = r.headers.get("Mcp-Session-Id")
        return _parse_body(raw)

    def call(self, tool, arguments=None):
        arguments = arguments or {}
        if self.session is None:
            try:
                self.initialize()
            except LoonError:
                pass  # Loon also accepts tools/call without initialize
        payload = {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                   "params": {"name": tool, "arguments": arguments}}
        r, raw = _post(self.url, self.headers, payload, self.session)
        d = _parse_body(raw)
        if isinstance(d, dict) and d.get("error"):
            err = d["error"]
            raise LoonError("%s: %s" % (tool, json.dumps(err, ensure_ascii=False)[:300]))
        res = d.get("result", d) if isinstance(d, dict) else d
        if isinstance(res, dict) and res.get("structuredContent") is not None:
            return res["structuredContent"]
        if isinstance(res, dict) and res.get("content"):
            text = res["content"][0].get("text", "")
            try:
                return json.loads(text)
            except Exception:
                return {"text": text}
        return res

    def tools(self):
        if self.session is None:
            self.initialize()
        payload = {"jsonrpc": "2.0", "id": 3, "method": "tools/list", "params": {}}
        _, raw = _post(self.url, self.headers, payload, self.session)
        return _parse_body(raw)["result"]["tools"]


def fetch_profile(c, name=None):
    """Return the full profile text (handles 16 KiB chunking + revision)."""
    text, off, rev = [], 0, None
    while True:
        args = {"offset": off}
        if rev:
            args["revision"] = rev
        if name:
            args["name"] = name
        r = c.call("loon_profile_get", args)
        text.append(r.get("content", ""))
        rev = r.get("revision")
        off = r.get("nextOffset")
        if not off:
            break
    return "".join(text)


def fetch_log(c, name=None, tail=False):
    chunks = []
    while True:
        args = {}
        if name:
            args["name"] = name
        if tail:
            args["tail"] = True
        else:
            args["offset"] = 0
        first = c.call("loon_log_get", args)
        chunks.append(first.get("content", ""))
        if tail:
            break
        rev, off = first.get("revision"), first.get("nextOffset")
        while off:
            r = c.call("loon_log_get", {"name": first.get("name") or name,
                                        "offset": off, "revision": rev})
            chunks.append(r.get("content", ""))
            rev, off = r.get("revision"), r.get("nextOffset")
        break
    return "".join(chunks)


def push_profile(path, gist_name=None, import_name=None):
    """Upload profile to a secret gist and import it as an inactive profile."""
    token = os.environ.get("GITHUB_TOKEN", "")
    if not token:
        raise LoonError("GITHUB_TOKEN is not set; needed to create the import URL")
    content = open(path, encoding="utf-8").read()
    fn = gist_name or os.path.basename(path)
    body = json.dumps({"description": "loon profile " + time.strftime("%Y-%m-%d %H:%M"),
                       "public": False,
                       "files": {fn: {"content": content}}}).encode()
    req = urllib.request.Request("https://api.github.com/gists", data=body, method="POST",
                                 headers={"Authorization": "Bearer " + token,
                                          "User-Agent": "minis-loon-skill",
                                          "Content-Type": "application/json"})
    d = json.loads(urllib.request.urlopen(req, timeout=30).read())
    raw = d["files"][fn]["raw_url"]
    c = Client()
    r = c.call("loon_profile_import", {"url": raw, "name": import_name or fn})
    return {"gist_id": d["id"], "raw_url": raw, "import": r}


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd = argv[1]
    c = Client()
    if cmd == "status":
        print(json.dumps(c.call("loon_status", {}), ensure_ascii=False, indent=1))
        return 0
    if cmd == "tools":
        kw = argv[2].lower() if len(argv) > 2 else ""
        for t in c.tools():
            if kw and kw not in t["name"].lower():
                continue
            desc = (t.get("description") or "").split("\n")[0][:110]
            args = ", ".join((t.get("inputSchema") or {}).get("properties", {}).keys())
            print("%-28s %s | %s" % (t["name"], desc, args))
        return 0
    if cmd == "call":
        if len(argv) < 3:
            print("usage: loonmcp.py call <tool> [json|-]")
            return 2
        raw = argv[3] if len(argv) > 3 else "{}"
        args = json.load(sys.stdin) if raw == "-" else json.loads(raw)
        print(json.dumps(c.call(argv[2], args), ensure_ascii=False, indent=1))
        return 0
    if cmd == "profile":
        name = out = None
        i = 2
        while i < len(argv):
            if argv[i] == "--out":
                out, i = argv[i + 1], i + 2
            elif argv[i] == "--name":
                name, i = argv[i + 1], i + 2
            else:
                i += 1
        text = fetch_profile(c, name)
        if out:
            with open(out, "w", encoding="utf-8") as f:
                f.write(text)
            print("wrote %s (%d chars)" % (out, len(text)))
        else:
            sys.stdout.write(text)
        return 0
    if cmd == "validate-profile":
        text = open(argv[2], encoding="utf-8").read()
        print(json.dumps(c.call("loon_profile_validate", {"content": text}),
                         ensure_ascii=False))
        return 0
    if cmd == "log":
        name, tail, out = None, False, None
        i = 2
        while i < len(argv):
            if argv[i] == "--name":
                name, i = argv[i + 1], i + 2
            elif argv[i] == "--tail":
                tail, i = True, i + 1
            elif argv[i] == "--out":
                out, i = argv[i + 1], i + 2
            else:
                i += 1
        text = fetch_log(c, name, tail)
        if out:
            with open(out, "w", encoding="utf-8") as f:
                f.write(text)
            print("wrote %s (%d chars)" % (out, len(text)))
        else:
            sys.stdout.write(text)
        return 0
    if cmd == "push-profile":
        path = argv[2]
        name = None
        if "--name" in argv:
            name = argv[argv.index("--name") + 1]
        print(json.dumps(push_profile(path, import_name=name), ensure_ascii=False))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
