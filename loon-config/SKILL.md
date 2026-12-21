---
name: loon-config
version: 1.0.0
description: Audit, diagnose and safely fix a Loon iOS proxy profile (.lcf) via the Loon MCP server — syntax validation, rule/plugin/subscription checks, DNS poisoning, log triage, backups, version bumps. Use when asked to check/fix Loon config (检查 Loon 配置, 排查分流, DNS 泄漏, 插件不生效, 规则不命中).
triggers: loon, 分流, 代理配置, 规则, lcf
---

# Loon config audit & repair (via Loon MCP)

Everything here is driven through the local Loon MCP server
(`http://127.0.0.1:9270/mcp`, configured in `/var/minis/mcp-servers/servers.json` as
`loon`). Use `scripts/loonmcp.py` — it reads the URL/headers from servers.json,
expands `$ENV`, handles 16 KiB chunking and the initialize handshake.

```bash
L=/var/minis/skills/loon-config/scripts/loonmcp.py
python3 $L status                                  # active profile + flow mode
python3 $L profile --out /tmp/cur.lcf              # dump the ACTIVE profile verbatim
python3 $L validate-profile /tmp/cur.lcf           # syntax check, no save
python3 $L call loon_rule_stats '{}'               # 25k rules counted by type/policy/source
python3 $L call loon_rule_match '{"host":"www.google.com","resolve":true,"trace":true}'
python3 $L call loon_dns_query '{"host":"www.google.com","type":"A"}'
python3 $L call loon_benchmark_group '{"group":"香港自动策略"}'
python3 $L log --tail --out /tmp/tail.log          # last 16 KiB of the tunnel log
python3 $L push-profile /tmp/new.lcf --name LoonV9...lcf   # gist upload + loon_profile_import
```

The 111 tools are listed in `references/mcp-tools.md`; run `python3 $L tools <kw>` for
live schemas. Official docs snapshot (nsloon.app) is in `references/docs/` — read
`General.txt`, `DNS.txt`, `Rule.txt`, `Policy_policygroup.txt`, `Script_script_v2.txt`,
`Plugin.txt`, `Rewrite_rewrite_v2.txt`, `Scheme.txt` before proposing syntax changes.
`references/checklist.md` has the per-section audit steps and `references/pitfalls.md`
the field-tested traps (with the 2026-12-20/21 audit evidence).

## Hard rules

- **Never overwrite the active profile file from the shell.** Loon does not hot-reload
  `mounts/loon/Configs/*.lcf`; writes there are invisible to the running app and stop
  to sync. The only ways to change the on-device profile are the MCP mutators
  (`loon_rule_*`, `loon_plugin_*`, `loon_host_add`, `loon_script_*`, `loon_rewrite_*`,
  `loon_policy_*`, `loon_mitm_*`, `loon_node_*`) or `loon_profile_import` (new profile).
- **MCP cannot activate a profile.** `loon_profile_import` returns
  `{"saved": true, "activated": false}`. After importing, tell the user to tap the
  profile in Loon → 配置 → 使用配置, then re-run `loon_status` to confirm
  `activeProfile`. Say this every time instead of claiming it is live.
- **Always back up before editing.** `loonmcp.py profile --out
  /var/minis/workspace/loon/backup/<name>-<ts>.lcf` (md5 it and mention it).
  A backup dropped inside `mounts/loon/Configs/` will show up as a fake profile in the
  Loon list — keep backups in workspace, not in Configs.
- **Validate before anything is saved.** `loon_profile_validate` for the whole text,
  `loon_rule_validate` / `loon_policy_validate` / `loon_node_filter_validate` /
  `loon_host_validate` / `loon_plugin_validate` / `loon_script_validate` /
  `loon_rewrite_validate` / `loon_mitm_validate` per line. All are read-only and cheap.
- **Bump the version.** Every substantive profile edit gets a new `# Version: Vn (...)`
  line plus `# Date:` in the header and a short note of what changed and *why* (the
  measured evidence). Keep the previous version's file untouched.
- **Never invent evidence.** Findings must be backed by a tool result (a rule_match,
  a dns_query, a log line, a validate error with line number). Say "not verified"
  when you only suspect something.
- **Never disable/delete a subscription, node or rule the user relies on without
  asking.** Destructive MCP tools are marked `destructive` in `references/mcp-tools.md`.
- Secrets (bearer tokens, profile secrets, node passwords) must never be echoed into
  chat; privacy mode masks env values — don't try to work around it.

## Workflow: "check my Loon config"

1. `status` + `profile --out` → md5, size, header version.
2. `validate-profile` on the dump.
3. Structural inventory from the dump: sections, counts, and the parts that bite:
   - `[General]` sorted/known keys; compare against `references/docs/General.*`.
   - `[Rule]` local rules → `loon_rule_validate` with `checkPolicy` (skip
     `checkDuplicates` against the live profile — it always reports duplicates
     because the active profile already contains them).
   - `[Proxy Group]` / `[Remote Filter]` → per-line `loon_policy_validate` /
     `loon_node_filter_validate`; flag unused groups/filters.
   - `[Remote Rule]` / `[Remote Proxy]` → `loon_rule_info` / `loon_rule_stats` /
     `loon_rule_list source=subscription includeDisabled=true`; flag subscriptions
     whose rule count dominates the total, or whose last update failed.
   - `[Plugin]` → see "Plugin audit" below.
   - `[Host]`, `[Rewrite]`, `[Script]`, `[MITM]` → per-line validators.
4. Live checks: `loon_rule_stats`, `loon_status`, `loon_log_level_get`, recent
   `log --tail`, `loon_memory`. Then pick 5–10 representative hosts and run
   `loon_rule_match resolve+trace` (Google, YouTube, Telegram, Netflix, a CN site,
   an Emby host, the LAN gateway). Compare the resolved IP against a real answer —
   see "DNS poisoning" below.
5. Report: table of ✅/❌ by section, then ranked problems with evidence, then a
   concrete fix plan. Do not start editing until the user approves the plan (or the
   user explicitly asked for the fix in the same message).

## DNS poisoning is the #1 thing to check

`dns-server = system` means Loon sends plain UDP to the router (`192.168.31.1:53`),
which is DNAT-hijacked and poisoned. Evidence pattern from a real device:

- `www.google.com` → 157.240.7.20 (Meta range), `www.youtube.com` → 31.13.92.37
- `www.linkedin.com` → 52.130.75.155 → matches `GEOIP,cn` → **routed DIRECT** (wrong)
- `news.ycombinator.com` → 118.193.240.37 → also routed DIRECT
- correct answers come back from `doh.pub` / `dns.alidns.com` through `$httpClient`
  but DoH through Loon's DNS stack can *also* return poisoned answers when the domain
  was already poisoned in cache. Treat any answer whose IP is a Facebook/Meta
  `157.240.* / 31.13.*` for a non-Meta domain as poisoning.

Safe `[General]` DNS block (validated, used in V8):

```ini
doh-server = https://dns.alidns.com/dns-query
dns-server = 223.5.5.5,119.29.29.29
hijack-dns = *:53
```

- Do **not** add `doh.pub` next to alidns: concurrent queries hit 429 ("DoH parser
  response failed" + base64 nginx HTML in the log). One DoH only; Loon falls back to
  the UDP servers and logs `All DNS server response empty` when the DoH fails.
- `hijack-dns = *:53` hijacks all port-53 traffic; older configs used
  `8.8.8.8:53,8.8.4.4:53`.
- `ip-mode = prefer-v4` is the default in these profiles; `v6-only`/`ipv6-vif = off`
  only when the user asks.
- `dns.google` is REJECTed by ad-block plugins — never pick it as a DoH endpoint.
- `loon_dns_query` answers report the `server` used; `system`/`192.168.31.1` in that
  field means the poisoned path. `via: tunnel`.
- To compare cleanly use the script runtime (see below):
  `$dns.query({domain, protocol:"doh", server:"https://dns.alidns.com/dns-query"})`.

## Plugin audit

Per entry in `[Plugin]`:

1. Fetch the URL with UA `Loon/1029 CFNetwork/1496.0.7 Darwin/23.5.0` (kelee.one and
   ddgksf2013.top 403 without it; `script.hub` no longer resolves — those entries
   only work from cache, flag them).
2. `python3 $L call loon_plugin_validate '{"plugin":"<full text>"}'`.
3. Known failure modes (all seen on a real device 2026-12-20):
   - `request if ${url} ~ = /.../` — space in `~ =` ⇒ Loon drops the whole line
     ("`~` 后必须是 `=`"). Must be `~=`.
   - `[Argument]` lines like `开关 = type=select,editable=false` ⇒ invalid; valid forms
     are `name = input,"x",type=string`, `select,"A","B"`, `switch,true,type=boolean`.
     Delete the block if nothing references `${name}`.
   - `[MITM] hostname =` lines glued together by an upstream merge
     (`foo.comhostname = bar.com`) ⇒ "Invalid hostname pattern in [MITM]".
   - A `.js` file listed as a plugin ⇒ "Expected a plugin section header" — disable it.
   - Plugin files with a dead script URL (ddgksf2013.top returns an HTML index) ⇒
     script silently no-ops. Prefer pointing at a copy inside the user's repo.
4. To refresh: `loon_plugin_update {"url": ...}`. It **fails with 302** on
   `https://github.com/u/r/raw/...` links; use the `raw.githubusercontent.com` URL
   instead (`loon_plugin_add` accepts it and appends with `tag=`). Verify no new
   `插件[tag=...]存在N条异常脚本配置无法解析` line appears in `log --tail`.
5. `loon_plugin_set_enabled` toggles without losing files/arguments.

## Script runtime for live probes

`loon_script_run` runs JS **inside** the live tunnel (best way to test real egress):

```js
$httpClient.get({url:"https://example.com"}, function(e,r,b){ $done({e:e?String(e):null,s:r&&r.status,len:b?String(b).length:0}); });
$dns.query({domain:"www.google.com", protocol:"doh", server:"https://dns.alidns.com/dns-query", timeout:2500},
           function(e,r){ $done({err:e?e.code:null, a:(r.answers||[]).map(x=>x.value)}); });
```

- Don't pass a tiny `timeout:` to `$httpClient` — 8–10 s values caused instant
  "Request timeout" errors on a healthy tunnel; omit it or use wide values.
- `$notification.post` etc. exist; `$done()` must be called exactly once.
- The response is truncated in the tool result; `logs` and `hasMore`/`offset` +
  `runId` page through it.

## Log triage: what is noise vs. what matters

Read with `loon_log_get` (16 KiB chunks; `tail: true` for the newest chunk; a plain
`offset` without `revision` is rejected — `loonmcp.py log` handles this).

| Pattern | Meaning |
|---|---|
| `[RuleV2] 规则未完整加载` + `域名规则读取失败` bursts right after `Restart VPN Now` | restart race; check it is gone later, not a config error |
| `HY2-STREAM-OPEN-FAIL-UNTRACK ... NXDOMAIN` for a host nobody owns | dead cached nodes; usually heals after restart/refresh |
| `DoH parser response failed. DOH server:<url>` + `All DNS server response empty` | DoH endpoint 429/timeout ⇒ drop the second DoH server |
| `[MCP] Failed to synchronize shared settings` | harmless, frequent |
| `插件[tag=...]存在N条异常脚本配置无法解析` | see Plugin audit |
| `SSL handshake failed ... certificate unknown` | a client rejecting MITM cert — usually fine |
| `DNS O UDP Send A query ... timeout` | plain UDP DNS path (poisoned path) is being used |

Long log scans: fetch once to `/tmp`, then `grep -o` counts instead of issuing
thousands of MCP calls (each call is ~1–2 s).

## Editing safely

- Prefer small MCP mutators: they write the active profile for you and report
  `{applied, saved, published, fileRevision}`. Check `saved:true` then verify by
  re-reading the profile.
- For changes no MCP tool covers (e.g. `[General]` DNS lines): copy the active
  profile dump → edit locally → `validate-profile` → **new name + bumped version** →
  `push-profile` (secret gist + `loon_profile_import`) → ask the user to activate.
  Give the old file's backup path.
- Keep profile comments in the same language/style as the file (these profiles are
  Chinese, annotate with measured evidence and dates).
- Cleanup after import: remove throw-away gists (`DELETE /gists/<id>`) and tell the
  user to delete the duplicate entries in Loon's profile list.

## Reporting checklist

- what was checked (sections + counts), what passed, what failed with evidence;
- ranked problem list (severity, evidence, fix);
- what was changed (files, commits, version bump) and what the user must tap;
- anything left optional / unverified.

Details, per-section checks and the real findings from the 2026-12-20 audit:
`references/checklist.md` and `references/pitfalls.md`.
