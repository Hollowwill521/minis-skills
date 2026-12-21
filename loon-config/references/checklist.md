# Audit checklist (per section of a .lcf)

Run in order. Every step is read-only unless marked MUTATE.

## 0. Snapshot

```bash
L=/var/minis/skills/loon-config/scripts/loonmcp.py
python3 $L status
python3 $L profile --out /tmp/cur.lcf && md5sum /tmp/cur.lcf && wc -c /tmp/cur.lcf
python3 $L validate-profile /tmp/cur.lcf
```

Note the `# Version:` and `# Date:` header lines, the active profile name and
`flowMode` (`rule` / `proxy` / `direct`).

## 1. [General]

- List keys: `grep -n '^[a-z-]* *=' /tmp/cur.lcf` within the section.
- Compare against `references/docs/General.txt` (valid keys and meaning).
  `sni-sniffing`, `disable-stun`, `disconnect-on-policy-change`, `real-ip`,
  `dns-reject-mode`, `domain-reject-mode`, `udp-fallback-mode`, `ip-mode`,
  `ipv6-vif`, `interface-mode`, `test-timeout`, `internet-test-url`,
  `proxy-test-url`, `geoip-url`, `ipasn-url`, `skip-proxy`, `bypass-tun`,
  `include-tun`, `ssid-trigger`, `allow-wifi-access`, `wifi-access-*-port`.
- **Look specifically for `dns-server = system`** and any `doh-server` / `hijack-dns`.
  See SKILL.md "DNS poisoning".
- Sanity: `internet-test-url` must be reachable without the proxy; `proxy-test-url`
  should be a small 204 URL (gstatic / qualcomm.cn — qualcomm.cn 403s from some
  networks but the node test tolerates it).
- `skip-proxy` / `bypass-tun` should NOT contain the LAN range if LAN is meant to be
  routed per-SSID by a rule (these profiles rely on `IP-CIDR,192.168.0.0/16,家里内网`).

## 2. [Proxy] / [Remote Proxy] / [Remote Filter]

- Local nodes: `loon_node_validate {"node": "<line>"}` per line.
- Unreferenced local nodes: grep the name in `[Proxy Group]`, `[Rule]`, `[Remote Rule]`.
- `[Remote Proxy]` entries: fetch each subscription URL with UA
  `Loon/1029 CFNetwork/1496.0.7 Darwin/23.5.0`; check HTTP 200, non-empty, and that
  the content parses (Clash YAML for `不知道`, native lines for the others).
  Decode base64 payloads before searching.
- `[Remote Filter]`: `loon_node_filter_validate {"config": "<line>"}`, then
  `loon_node_filter_get {"filter": name, "limit": 1}` to see member count 0-`n`.
  Flag 0-member filters and filters no group references.
- `parser-plugin=...` in a subscription: verify a plugin with that id/tag exists
  (check the `[Plugin]` list for the matching hash/URL or tag).

## 3. [Proxy Group]

- `loon_policy_validate {"config": "<line>"}` per line (accepts one `[Proxy Group]` line).
- `loon_policy_list` gives, per group: type, member count, current `selected`.
- `loon_policy_get {"group": name}` pages members with their source — useful to spot
  groups that ended up with 0 real members or to count nodes per subscription.
- Flag: unused groups, `ssid` groups whose comment claims fallback behaviour (an
  `ssid` group ignores `url=`/`interval=` — only `default=`, `cellular=`, `"SSID"=`
  work), `select` groups with nothing selected, `url-test` groups whose test URL is
  blocked.
- `loon_benchmark_group {"group": name}` measures every member (slow: seconds per
  node) — only for the 1–3 groups that matter.

## 4. [Rule]

- Batch-validate local rules: `loon_rule_validate {"rules": [...], "checkPolicy": true}`
  (up to 100 lines). **Do not** pass `checkDuplicates: true` when validating the
  live profile's own lines — it compares against the active profile and flags every
  line as `duplicate_rule`.
- `loon_rule_stats {}` → totals by type/policy/source. Sanity: `FINAL` exists, the
  `GEOIP,cn,DIRECT` rule from the CN REGION subscription is last among remote rules,
  and no single subscription dominates (e.g. 18.5k of 25k rules from a Speedtest list).
- `loon_rule_search {"keyword": ...}` for anything suspicious; `loon_rule_info` for a
  subscription's cache (`cached`, `bytes`, `count`, `updatedAt`).
- `loon_rule_match {"host": ..., "resolve": true, "trace": true}` is the ground
  truth for "where does this go". `needs_dns` ⇒ add `resolve`. Results include `ip`,
  `policy`, `type`, `sourceName`, `otherCandidates`.
- `loon_rule_match_batch` (up to 20 requests, with optional `expectedPolicy`) for
  regression checks.
- `revision` in results is the live rule-set revision — changes when the profile is
  reloaded; not a config error.

## 5. [Remote Rule]

- `loon_rule_list {"source": "subscription", "includeDisabled": true}` → positions,
  tags, policy, enabled.
- `loon_rule_info {"name": tag}` → `cached`, `bytes`, `count`, `updatedAt`.
  `cached:false` + `count:null` on an enabled subscription = never downloaded ⇒
  flag.
- `loon_rule_update {"name": tag}` refreshes a subscription (MUTATE, network).
- `loon_rule_set_policy` / `loon_rule_set_enabled` / `loon_rule_move` change them.

## 6. [Host]

- Per line `loon_host_validate {"host": "<line>"}` (accepts `domain = ip`,
  `domain = server:...`, `ssid:X = server:...`, `ip-mode:` forms).
- `ssid:NAME = server:<ip>` maps a Wi-Fi network to a DNS server; harmless if unused.
- A fixed-IP entry overrides DNS for that name — make sure it is still intended
  (stale pins are a classic cause of "site broken only on my phone").

## 7. [Rewrite] / [Script]

- `loon_rewrite_validate {"rewrite": "<line>"}`; `loon_script_validate {"script": "<line>"}`.
- New syntax (3.5.1(983)+): `request if ${url} ~= /re/ then script("x.js") with ...`,
  `cron "0 8 * * *" then script(...)`, `response if ...`, `network-changed then ...`.
- Old syntax (`pattern script-path=...`) still parses; anything Loon reports as
  "异常脚本配置无法解析" is usually a Surge `name = type=http-request,pattern=...`
  line pasted into Loon.
- `.js` files referenced by local `script("maidanba.js")` live in
  `mounts/loon/Scripts/` — check the file exists.

## 8. [Plugin]

See SKILL.md "Plugin audit". Extra: `loon_rule_stats` `sources` lists every loaded
plugin with a rule count; a plugin that is enabled in `[Plugin]` but missing from
`sources` either has 0 rules or failed to load (it still appears with 0 — absent
means not loaded). Compare `#!name=` of each fetched plugin with the names in
`sources`.

## 9. [MITM]

- Parse `hostname = a, b, -c` → validate each with `loon_mitm_validate {"host": h}`.
- `loon_mitm_list {"limit": 100, "offset": n}` pages all hosts with their source
  plugin; `loon_mitm_status` shows whether MITM/capture is on and a cert exists.
- Flag: `*` TLD-level wildcards (`*.com`), more than 2 stars
  (`*.*.mgtv.*`), IP patterns (`111.31.104.*`), glued `...comhostname =` junk,
  duplicated hosts across plugins (harmless), a `-` exclusion (`-i.vip.iqiyi.com`).
- `loon_mitm_set_enabled` toggles MITM; `loon_mitm_add` / `loon_mitm_delete` manage host patterns.

## 10. Runtime evidence

- `loon_log_list` → newest `name`; `loon_log_get tail:true` → last 16 KiB;
  read the whole file for a time window by paging `offset` with the returned
  `revision` (see `loonmcp.py log`).
- Categorise with a counter script (normalise digits/URLs) rather than reading raw.
- `loon_memory` — if `availableBytes` is small, suspect too many rules.
- `loon_request_status` — request retention is off by default;
  `loon_request_enable` turns it on (MUTATE) and unlocks `loon_request_*`.
- `loon_capture_status` / `loon_capture_list` — if the user wants packet-level
  evidence. Captured bodies may contain secrets; don't dump them into chat.
- `loon_dns_query` vs a real DoH answer (see SKILL.md) — the poisoning check.
- `loon_benchmark_node {"node": name}` / `{"config": "<node line>"}` — single node
  latency; `loon_benchmark_udp` for UDP.

## 11. Cross-check against the previous version

If an older profile is on disk (`mounts/loon/Configs/LoonV6...`), diff the `[General]`
and `[Host]` sections — regressions between versions are the most common finding
(V7 → V8 changed `doh-server` to `dns-server = system` in this account).
