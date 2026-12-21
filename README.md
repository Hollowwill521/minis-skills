# minis-skills

[Minis](https://www.minis.ai) skills by Hollowwill.

## loon-config

Audit, diagnose and safely fix a Loon iOS proxy profile (`.lcf`) over the Loon MCP server
(`http://127.0.0.1:9270/mcp`).

- syntax validation (profile / rules / policy groups / filters / hosts / scripts / rewrites / MITM / plugins)
- rule, policy-group and subscription checks; `loon_rule_match` tracing; DNS poisoning checks
- log triage, backups and version bumps
- `scripts/loonmcp.py` — small MCP client / CLI (reads `servers.json`, handles 16 KiB chunking)

### Install

1. Settings → Skills → Import → GitHub URL of
   `loon-config/SKILL.md`
   (`github.com/Hollowwill521/minis-skills/blob/main/loon-config/SKILL.md`) — the other
   files of the folder are downloaded too, or
2. download the zip `loon-config.zip` and import it, or
3. copy the folder to `/var/minis/skills/loon-config/` and tap Rescan on the Skills page.

Contents: `SKILL.md`, `references/` (audit checklist, pitfalls, MCP tool catalog, nsloon.app docs snapshot), `scripts/loonmcp.py`.
