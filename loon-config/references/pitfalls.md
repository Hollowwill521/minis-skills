# Pitfalls, with the evidence from the 2026-12-20 / 12-21 audit

All items below were measured with the Loon MCP on a live iPhone (Loon 3.5.5(1029),
profile `LoonV7_Advanced_Config_By_iKeLee.lcf` → fixed in V8).

## DNS

- **`dns-server = system` is NOT "Loon's Fake DNS"** — in TUN mode Loon sends plain
  UDP to the router's resolver (`192.168.31.1:53`, also the IPv6 link-local), which
  is DNAT-hijacked and poisoned. Observed answers:
  `www.google.com → 157.240.7.20`, `www.youtube.com → 31.13.92.37`,
  `www.reddit.com → 69.171.235.22` (all Meta ranges), `www.wikipedia.org → 199.59.148.x`.
  The clean reference answers (fetched from the Minis computer's shell with
  `https://doh.pub/resolve?name=...&type=A`, i.e. *outside* the tunnel) are
  `142.251.x.x` for Google, `208.80.154.x` for Wikipedia, `151.101.x.x` for Reddit.
- Consequence beyond slowness: `www.linkedin.com → 52.130.75.155` matched
  `GEOIP,cn,DIRECT` → **foreign site routed DIRECT**; same for
  `news.ycombinator.com → 118.193.240.37` and `www.bing.com`.
- Even DoH from the phone can come back poisoned: a 2026-12-21 re-check via
  `$httpClient` on-device gave `dns.alidns.com → 157.240.7.20` for google.com and
  `52.130.75.155` for linkedin.com, while the same query from the Minis computer's
  shell returned the clean `142.251.x` / `104.18.41.41`. So the *reference* answer
  must be fetched outside the tunnel (from the shell / computer), never from the
  phone. Treat any Meta-range answer (`157.240.*`, `31.13.*`, `69.171.*`,
  `173.252.*`, `199.59.*`, `185.45.5.35`, `104.244.42.197`) for a non-Meta name as
  poisoning, whichever path produced it.
- DoH endpoint choice: `doh.pub` + `dns.alidns.com` together → 429 from doh.pub
  (log: `DoH parser response failed` + base64 of `429 Too Many Requests`).
  Use **one** DoH (`dns.alidns.com`), plus `dns-server = 223.5.5.5,119.29.29.29` and
  `hijack-dns = *:53`.
- `dns.google` is REJECTed by the ad-block plugin rule set (never use as endpoint).
- `https://1.1.1.1/dns-query` / `cloudflare-dns.com` DoH time out or fail TLS from
  this network; `$dns.query protocol:doh` to `dns.google` / `1.0.0.1` also times out.
- V6 had `doh-server = https://dns.alidns.com/dns-query`, `dns-server =
  223.5.5.5,119.29.29.29`, `hijack-dns = 8.8.8.8:53,8.8.4.4:53`, `ip-mode = v4-only`,
  `ipv6-vif = off`. V7 dropped all of it with the wrong claim that 1.1.1.1 was the
  cause of slow DNS. Diff against V6 before believing a "simplification" comment.

## Plugins

- `request if ${url} ~ = /re/ then script(...)` — the space breaks it:
  `loon_plugin_validate` → ``"`~` 后必须是 `=`"`` with a line number. Correct: `~=`.
  Log symptom: `插件[tag=哔哩哔哩VIP]存在2条异常脚本配置无法解析` on every reload.
- An upstream merge can glue two `[MITM]` lines: `cupid.51job*.comhostname =
  img01.51jobcdn.com` → `Invalid hostname pattern in [MITM]` at that line.
- `[Argument]` wrong form `开关 = type=select,editable=false` → parse error at the
  next line too (`选项 = 1`). Valid: `name = input,"x",type=string`,
  `name = select,"A","B",type=string`, `name = switch,true,type=boolean`.
  If `${name}` is never referenced, delete the whole `[Argument]` block.
- A `.js` file listed under `[Plugin]` → `Expected a plugin section header.`
  (`ydm.js`, `mr.js`). Disable them (`loon_plugin_set_enabled`).
- `ddgksf2013.top/scripts/bilibili.vip.js` now serves an HTML page (墨鱼手记 index) —
  the remote script is dead. Keep a copy inside your own repo and point the plugin
  at `raw.githubusercontent.com`.
- `raw.githubusercontent.com/.../bilibili.Plugin` vs
  `github.com/.../raw/main/...`: `loon_plugin_update` with the `github.com` URL fails
  with `{"error":"plugin_download_failed","status":302}` (Loon doesn't follow the
  redirect). Use the raw URL — `loon_plugin_add` with the raw URL works and appends
  `, tag=...`. Then delete the old `github.com` entry.
- `kelee.one` plugin URLs return 403 to generic UAs — fetch with
  `Loon/1029 CFNetwork/1496.0.7 Darwin/23.5.0` (the Loon CFNetwork UA).
- `script.hub` no longer resolves (NXDOMAIN via DoH too). 16 enabled plugins point at
  `http://script.hub/file/_start_/.../_end_/...plugin` — they keep working only from
  Loon's cache; refreshing/uninstalling will lose them. Flag, don't blindly delete.
- A plugin enabled but missing from `loon_rule_stats`' `sources` list didn't load
  (or has no rules). The list has 74–76 entries; 19 `[Plugin]` lines are `enabled=false`.
- `loon_plugin_add` on an already-present URL/name may error with 302 if the existing
  entry uses the github.com URL — add the raw URL first, then delete the old one.

## Rules / policy groups

- `loon_rule_validate` with `checkDuplicates: true` on the active profile's own rules
  flags every rule (`duplicate_rule`) — that is expected; omit it.
- A subscription with 18,500 rules (Speedtest Intl) is 74 % of 25,037 total; it also
  sets `policy=测速` for a whole `测速` group. Consider disabling but ask first.
- `ssid` policy group ignores `url=`, `interval=`, `fallback` — only `default=`,
  `cellular=`, `"SSID name"=` entries matter. A comment claiming "改为 fallback" on an
  `ssid` group is just stale (V7 `家里内网`).
- `GEOIP,cn,DIRECT` from the CN REGION subscription is *last* among remote rules by
  design; with poisoned DNS it still misroutes foreign names to DIRECT (see above).
- Duplicate policy/group names don't exist here; unused groups: `甲骨文`, `台湾自动策略`,
  `韩国自动策略`, `欧盟自动策略`, `0.1倍非日本时延优选`. Unused filters: `SNTP0.2`, `游戏节点` (0 members).
- `loon_rule_match` returns `needs_dns` for hosts that only match IP rules: re-run
  with `resolve: true`. `trace: true` shows candidates and the DNS decision.

## Logs

- 16 KiB chunk reads: pass `name` + `offset` + `revision` (from
  `loon_log_list`/previous `loon_log_get`); a bare `offset` returns
  `invalid_arguments`. `tail: true` gives the newest chunk.
- `Restart VPN Now` followed by `[RuleV2] 规则未完整加载` ×2, `域名规则读取失败` ×52,
  `地址规则读取失败` ×7 — a one-off reload race; the very next load is fine
  (24,782 rules, 458 scripts, 1,847 rewrites). Do not treat as a config error.
- `HY2-STREAM-OPEN-FAIL-UNTRACK ... lookup <host>: NXDOMAIN` for 5 dead hostnames
  (`em.43998362.xyz`, `vlogic.ybsdkl.cn`, `qaab.hollowwull.dpdns.org`,
  `rex.openharbor.dpdns.org`, `playzemby.mjji.de`) that appear in **no** current
  subscription (checked all 6, incl. disabled, plus base64 decode) — stale cached
  nodes; gone after restart.
- `[MCP] Failed to synchronize shared settings` — harmless, appears on every
  MCP write.
- `DoH parser response failed. DOH server:https://doh.pub/dns-query` —
  see DNS section.
- `插件[tag=...]存在N条异常脚本配置无法解析` — see Plugins section.

## Tools / API quirks

- `servers.json` headers can be `$$ENV` / `$ENV` (expanded by minis-mcp-cli, and by
  `loonmcp.py`). The loon entry currently stores the bearer token inline — prefer
  moving it to an env var and using `$$LOON_MCP_KEY`.
- The token given by the user may arrive split across two lines — join the halves
  (28 + 36 hex chars = 64) before testing.
- `loon_profile_get` returns at most 16 KiB per call; page with `nextOffset` and the
  same `revision` (revision changes on every reload — restart the read).
- `loon_rule_stats` returns one entry per plugin source (two plugins named `淘宝去广告`
  / `知乎去广告` appear twice — one per entry with different arguments).
- The active profile's *filename* can lag behind its content: on 2026-12-21 the
  active profile was still `LoonV7_Advanced_Config_By_iKeLee.lcf` while its text
  already had the V8 header and the DNS fix (the user swapped the content). Always
  read `loon_status.activeProfile` for the name and the `# Version:` line of the
  dumped text for what is really running.
- Writing to `mounts/loon/Configs/*.lcf` from the shell does **not** reach Loon and
  can disappear on sync; only MCP mutators / `loon_profile_import` change Loon state.
  Files written into Configs show up as extra profiles in `loon_profile_list`
  (e.g. a `.bak-20261220` file) — keep backups in the workspace.
- `loon_profile_import` never activates; `profile_already_exists` if the name is taken.
  Import under a dated name then ask the user to switch.
- Importing needs a URL reachable by Loon: a gist raw URL works; a `python3 -m
  http.server` on the Minis computer did **not** (phone timed out to 10.0.0.87:8765).
- Deleting a file from `mounts/loon/Configs` doesn't remove the profile from Loon's
  list immediately (if at all) — the profile lives in the app's store.
- `loon_script_run` JS runtime: `$httpClient.get({url, timeout: 8})` gave instant
  `"Request timeout"` errors even when the tunnel was healthy; with no `timeout`
  the same request returned 200 immediately. Don't use small timeout values.
- `$dns.query(options, callback)` — callback form, `options.domain`, optional
  `protocol` (`auto|udp|doh|doh3|quic`) + `server`; `$dns.query(...).then` fails
  ("callback must be a function").
- `$task` does not exist here; use `$httpClient`.

## Profile hygiene

- Header convention in this family: line 2 `# Date: YYYY-MM-DD HH:MM:SS`,
  line 4 `# Version: Vn（基于 V(n-1)；<date> <what changed>）`. Bump both, record the
  measured reason, and keep the previous file (V6 → V7 → V8 chain in
  `mounts/loon/Configs/`).
- Real audit result (V8): all 27 policy groups, 17 filters, 2 local nodes, 63 local
  rules, 3 scripts, 1 rewrite, 1 MITM host valid; 23 rule subscriptions cached;
  95 plugin entries (76 enabled) — 3 broken and fixed, 16 on dead script.hub,
  2 non-plugin `.js` disabled.
