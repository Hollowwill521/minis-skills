# Loon MCP tools (111, captured 2026-12-20 from server loon v1.0.0)

Fetch the live list any time: `loonmcp.py tools` or `loonmcp.py tools <kw>`.

## loon_benchmark (3)
- **loon_benchmark_node** — Measure latency using a saved node or a temporary node configuration.
  - args: config, node, source
- **loon_benchmark_group** — Measure a policy group and return all member results together when it finishes.
  - args: group*
- **loon_benchmark_udp** — Test UDP connectivity using a saved node or a temporary node configuration.
  - args: config, node, source

## loon_capture (14)
- **loon_capture_status** (readonly) — Check capture and access switches. With capture access, includes MITM status and active capture details. Times and durations are in milliseconds.
- **loon_capture_start** — Enable and persist iOS capture, or return the active captureId. Captured traffic may contain secrets. Requires capture access. Does not enable MITM or request retention.
- **loon_capture_stop** — Disable capture for new requests. In-flight requests can still finish saving. Requires capture access.
- **loon_capture_list** (readonly) — List up to 50 nonempty iOS captures across tunnels, newest first. Pass nextCursor as cursor for older captures. Requires capture access.
  - args: cursor
- **loon_capture_get** (readonly) — Get one iOS capture by captureId, including empty captures. Returns startTime in milliseconds, name, active state and saved request count. Requires capture access.
  - args: captureId*
- **loon_capture_export** (readonly) — Export one page of iOS captured HTTP traffic as HAR 1.2 JSON in content[0].text. Includes sensitive headers, logs and Base64 bodies. Requires capture access. Up to 50 entries and 20 MiB per response. Repeat the same arguments with log._loon.nextCursor as curso
  - args: maxDurationMs, remoteIP, cursor, minDownloadBytes, policy, since, ids, hasResponseBody, url, userAgent, urlModified, minUploadBytes, isFavorite, type, minDurationMs, hasMitm, script, contentType, limit, until, requestHeaderModified, domainKeyword, source, hasRequestBody, hasSNI, plugin, domain, includeOriginal, responseBodyModified, status, mitmHost, rule, includeBody, responseHeaderModified, keyword, rewrite, afterId, sni, hasRewrite, captureId*, port, statusCode, requestBodyModified, subscription, hasScript, interface, remotePort, statusCodeModified
- **loon_capture_requests** (readonly) — List up to 50 captured HTTP requests, newest record ID first. Repeat filters with nextCursor. Body flags describe the recorded session, not file availability. No headers, URL queries or bodies. Requires capture access.
  - args: maxDurationMs, remoteIP, cursor, minDownloadBytes, policy, since, ids, hasResponseBody, url, userAgent, urlModified, minUploadBytes, isFavorite, type, minDurationMs, hasMitm, script, contentType, limit, until, requestHeaderModified, domainKeyword, source, hasRequestBody, hasSNI, plugin, domain, responseBodyModified, status, mitmHost, rule, responseHeaderModified, keyword, rewrite, afterId, sni, hasRewrite, captureId*, port, statusCode, requestBodyModified, subscription, hasScript, interface, remotePort, statusCodeModified
- **loon_capture_body** (readonly) — Read a byte range of a saved request or response body. Use id from loon_capture_requests or HAR _loon.recordId. May contain credentials. Effective selects the modified body when recorded. Repeat with nextOffset. Use base64 for exact bytes. Requires capture acc
  - args: offset, length, id*, captureId*, direction*, encoding, variant
- **loon_capture_rename** — Rename a capture by captureId. Requires capture access.
  - args: name*, captureId*
- **loon_capture_delete** (destructive) — Permanently delete non-favorite requests and bodies from one stopped capture. Retain the task if it contains favorites. Requires capture access.
  - args: captureId*
- **loon_capture_storage** (readonly) — Sum saved capture file sizes in bytes, including favorite copies and ZIPs. Omit captureId for all captures. Excludes the shared database. Requires capture access.
  - args: captureId
- **loon_capture_set_favorite** — Set favorite for a finished request using captureId and id from loon_capture_requests. False removes the favorite while keeping the original. Requires capture access.
  - args: id*, captureId*, favorite*
- **loon_capture_favorites** (readonly) — List favorite captured requests newest ID first, optionally within one capture. Pass nextCursor as cursor. Requires capture access.
  - args: limit, captureId, cursor
- **loon_capture_preview** (readonly) — Preview one original capture by captureId and record id. Supply rewrite, script, or both. Rewrite runs first, then Script matches and processes the result. Script requires exactly one of code or url and script management access. Requires capture access. Only s
  - args: script, id*, code, includeBody, rewrite, captureId*, includeOriginal, url

## loon_dns (1)
- **loon_dns_query** — Resolve a domain through the connected Loon tunnel.
  - args: host*, server, type

## loon_host (3)
- **loon_host_validate** (readonly) — Validate a single [Host] line without resolving DNS or changing the profile. Supports IPs, aliases, DNS servers, SSID and IP mode.
  - args: host*
- **loon_host_add** (destructive) — Prepend one Host entry. Set temporary=true for this VPN session only, false to save in the active profile. Requires configuration management.
  - args: host*, temporary*
- **loon_host_delete** (destructive) — Remove one exact [Host] line from the active profile, or pass temporary=true for this VPN session. Requires configuration management. Does not edit subscriptions or plugins.
  - args: host*, temporary

## loon_log (4)
- **loon_log_list** (readonly) — List tunnel logs newest first, with byte sizes and Unix modification times.
- **loon_log_get** (readonly) — Read a tunnel log in 16 KiB UTF-8 chunks. Omit name for the latest log. For more, pass the returned name, revision and nextOffset as offset. Appends are excluded until a new read.
  - args: name, offset, revision, tail
- **loon_log_level_get** (readonly) — Get the current tunnel log level.
- **loon_log_level_set** — Apply and save the tunnel log level.
  - args: level*

## loon_memory (1)
- **loon_memory** (readonly) — Read the tunnel process memory footprint in bytes. Returns usedBytes and, when available, peakBytes since process launch and availableBytes of current process headroom.

## loon_mitm (8)
- **loon_mitm_status** (readonly) — Check MITM switch, certificate runtime, Wi-Fi sharing, capture and management permission. Does not return domains.
- **loon_mitm_validate** (readonly) — Validate one MITM hostname pattern. Supports *, ? and a leading - for exclusions. No network access.
  - args: host*
- **loon_mitm_list** (readonly) — List MITM patterns by source, excluding extra capture settings. Plugins and scripts are read-only. Repeat filters with nextOffset. Requires MITM management.
  - args: limit, source, offset, excluded, keyword
- **loon_mitm_match** (readonly) — Explain the MITM decision for a new HTTPS connection. Set diagnose=true to also check recent handshake failures when request access and retention are enabled.
  - args: host*, diagnose
- **loon_mitm_add** (destructive) — Set temporary=true for a VPN session inclusion overriding exclusions, false to save an inclusion or exclusion in the active profile. Requires MITM management.
  - args: host*, temporary*
- **loon_mitm_delete** (destructive) — Delete an exact pattern from the active profile or, with temporary=true, from the current VPN session. Requires MITM management.
  - args: host*, temporary
- **loon_mitm_replace** (destructive) — Replace one exact pattern with newHost. Set temporary=true to change the VPN session only. Requires MITM management.
  - args: newHost*, host*, temporary
- **loon_mitm_set_enabled** (destructive) — Set and persist the MITM switch. Enabling requires a certificate. Domain lists are unchanged. Requires MITM management.
  - args: enabled*

## loon_node (14)
- **loon_node_add** (destructive) — Add one local node and refresh policy groups. Requires configuration management. Custom script nodes also require script management.
  - args: node*
- **loon_node_subscribe** (destructive) — Download and parse a node subscription. Requires configuration management. Using parserPlugin also requires script management. Only run a trusted parser, including in dryRun.
  - args: dryRun, name, parserArguments, parserPlugin, url*
- **loon_node_validate** (readonly) — Validate node syntax without saving or downloading.
  - args: node*
- **loon_node_update** (destructive) — Replace a local node with the same name.
  - args: revision, name*, node*
- **loon_node_delete** (destructive) — Delete one local node, remove references and redirect matching rules to DIRECT.
  - args: revision, name*
- **loon_node_subscription_refresh** (destructive) — Specify exactly one subscription name or URL. Refresh downloads the source. Enable reuses cached nodes. Disable retains the cache. Delete removes references.
  - args: revision, name, url
- **loon_node_subscription_set_enabled** (destructive) — Specify exactly one subscription name or URL. Refresh downloads the source. Enable reuses cached nodes. Disable retains the cache. Delete removes references.
  - args: revision, enabled*, name, url
- **loon_node_subscription_delete** (destructive) — Specify exactly one subscription name or URL. Refresh downloads the source. Enable reuses cached nodes. Disable retains the cache. Delete removes references.
  - args: revision, name, url
- **loon_node_filter_list** (readonly) — List definitions and member counts (node filter). Requires configuration management.
  - args: limit, revision, offset
- **loon_node_filter_get** (readonly) — Read the definition and one page of members with sources (node filter). Requires configuration management.
  - args: revision, filter*, offset, limit
- **loon_node_filter_validate** (readonly) — Validate syntax and references without saving (node filter).
  - args: nodes, config*
- **loon_node_filter_add** (destructive) — Add a definition to the active profile (node filter). Requires configuration management.
  - args: nodes, config*
- **loon_node_filter_update** (destructive) — Replace a definition under the same name (node filter). Requires configuration management.
  - args: revision, config*, filter*, nodes
- **loon_node_filter_delete** (destructive) — Delete a filter and remove group references (node filter). Requires configuration management.
  - args: filter*, revision

## loon_plugin (6)
- **loon_plugin_validate** (readonly) — Check plugin syntax only. Returns valid and, on failure, a message and a 1-based line when available. No profile, platform, policy, resource or JavaScript checks.
  - args: plugin*
- **loon_plugin_add** (destructive) — Install an HTTP(S) plugin first in [Plugin]. Optional tag and default policy. Requires configuration management and permissions for the included features.
  - args: revision, url*, tag, policy
- **loon_plugin_update** (destructive) — Download a plugin and its resources again. Specify exactly one URL or unique tag. Keeps the configuration line, arguments and permissions. Requires configuration management and permissions for the included features.
  - args: url, tag, revision
- **loon_plugin_delete** (destructive) — Remove a plugin, its settings, rules and remote resource caches. Shared caches are also removed. Specify exactly one URL or unique tag. Requires configuration management.
  - args: url, tag, revision
- **loon_plugin_set_enabled** (destructive) — Set enabled for a plugin by URL or unique tag. Disabling retains files and arguments. Enabling requires cached files and included feature permissions.
  - args: revision, enabled*, url, tag
- **loon_plugin_set_argument** (destructive) — Set one declared [Argument] by its exact key. Specify url or unique tag. Use a boolean for switches, a listed value for selects, and text or a number for inputs. Preserves enabled state. Requires configuration management and permissions for included features.
  - args: revision, argument*, value*, url, tag

## loon_policy (6)
- **loon_policy_list** (readonly) — List definitions and member counts (policy group). Requires configuration management.
  - args: limit, revision, offset
- **loon_policy_get** (readonly) — Read the definition and one page of members with sources (policy group). Requires configuration management.
  - args: revision, group*, offset, limit
- **loon_policy_validate** (readonly) — Validate syntax and references without saving (policy group).
  - args: config*
- **loon_policy_add** (destructive) — Add a definition to the active profile (policy group). Requires configuration management.
  - args: config*
- **loon_policy_update** (destructive) — Replace a definition under the same name (policy group). Requires configuration management.
  - args: group*, config*, revision
- **loon_policy_delete** (destructive) — Delete a group, remove references and redirect matching rules to DIRECT (policy group). Requires configuration management.
  - args: group*, revision

## loon_profile (5)
- **loon_profile_list** (readonly) — List local profile filenames and the active profile. Does not read their contents.
- **loon_profile_get** (readonly) — Read a listed profile verbatim, including secrets, only with permission. Omit name for the active profile. Append content in order. While truncated, repeat the same name, pass nextOffset as offset and keep the same revision. Restart if the revision changes. Ea
  - args: name, offset, revision
- **loon_profile_validate** (readonly) — Check Loon profile text for syntax errors. Returns valid and the first error line when available. Does not save, download resources or check certificate validity.
  - args: content*
- **loon_profile_create** — Create a new inactive profile from Loon’s default template. Requires configuration management. Never replaces or activates a profile.
  - args: name*
- **loon_profile_import** — Download and validate a new inactive profile. Omit name to use the URL filename. Requires configuration management. Never replaces or activates a profile.
  - args: url*, name

## loon_request (17)
- **loon_request_status** (readonly) — Check whether request retention and MCP network diagnostics are enabled. Does not return any records.
- **loon_request_enable** — Enable and persist Loon's Retain Request Records setting. Requires network diagnostics in AI settings. Does not start packet capture.
- **loon_request_list** (readonly) — Read up to 50 retained request summaries in the current tunnel, newest first. Set limit=1 for the latest match. Requires access and retention. Repeat filters with nextCursor as cursor for older requests. Different filters must all match, arrays match any value
  - args: maxDurationMs, remoteIP, cursor, minDownloadBytes, policy, since, url, userAgent, minUploadBytes, type, minDurationMs, hasMitm, script, contentType, limit, until, domainKeyword, source, hasSNI, plugin, domain, status, mitmHost, rule, keyword, rewrite, afterId, sni, hasRewrite, port, statusCode, subscription, hasScript, interface, remotePort
- **loon_request_get** (readonly) — Read one retained request in the current tunnel by its list id. Includes connection, recorded timing in milliseconds, rule and plugin matches, raw headers and processing log when available. These may contain credentials or cookies. No request or response bodie
  - args: id*
- **loon_request_stats** (readonly) — Summarize all matching retained requests in this tunnel. Durations exclude incomplete records. Policy is the first path component, node the final target including DIRECT/REJECT.
  - args: maxDurationMs, remoteIP, minDownloadBytes, policy, since, url, userAgent, minUploadBytes, type, minDurationMs, hasMitm, script, contentType, until, domainKeyword, source, hasSNI, plugin, domain, status, mitmHost, rule, keyword, rewrite, afterId, sni, hasRewrite, port, statusCode, subscription, hasScript, interface, remotePort
- **loon_request_top** (readonly) — Rank groups in filtered requests. One request counts once per distinct matching group. Policy is the first path component, node the final target. Failures include MITM failures.
  - args: maxDurationMs, remoteIP, minDownloadBytes, policy, since, url, userAgent, minUploadBytes, groupBy*, type, minDurationMs, hasMitm, script, contentType, limit, until, domainKeyword, source, hasSNI, plugin, domain, orderBy, status, mitmHost, rule, keyword, rewrite, afterId, sni, hasRewrite, port, statusCode, subscription, hasScript, interface, remotePort
- **loon_request_diagnose** (readonly) — Inspect recorded evidence and possible issues for one request. Does not send traffic or evaluate current rules.
  - args: id*
- **loon_request_diff** (readonly) — Compare two recorded requests from id to compareId. Header changes omit values. No bodies.
  - args: id*, compareId*
- **loon_request_trace** (readonly) — Recorded events in log order, timing and observed matches. Log entries may contain secrets. No simulation.
  - args: id*
- **loon_request_analyze** (readonly) — Find patterns in filtered requests and return sample IDs. Findings are leads, not proof of cause. Narrow the time range for busy tunnels.
  - args: maxDurationMs, remoteIP, minDownloadBytes, policy, since, url, userAgent, minUploadBytes, type, minDurationMs, hasMitm, script, contentType, until, domainKeyword, source, hasSNI, plugin, domain, status, mitmHost, rule, keyword, rewrite, afterId, sni, hasRewrite, port, statusCode, subscription, hasScript, interface, remotePort
- **loon_request_watch** (readonly) — Long poll up to 50 new records in increasing id order. Set limit=1 to wait for one match. Repeat with nextAfterId as afterId. Without afterId, start at the current end. Timeout in seconds.
  - args: maxDurationMs, remoteIP, minDownloadBytes, policy, since, url, userAgent, minUploadBytes, type, minDurationMs, hasMitm, script, contentType, limit, until, domainKeyword, source, hasSNI, plugin, domain, status, mitmHost, rule, keyword, rewrite, afterId, sni, hasRewrite, port, statusCode, timeout, subscription, hasScript, interface, remotePort
- **loon_request_assert** (readonly) — Check the entire filtered set. Every returned request must satisfy expect. Minimum count defaults to 1 unless maxCount is 0.
  - args: maxDurationMs, remoteIP, minDownloadBytes, policy, since, expect*, url, userAgent, minUploadBytes, type, minDurationMs, hasMitm, script, contentType, until, domainKeyword, source, hasSNI, plugin, domain, status, mitmHost, rule, keyword, rewrite, afterId, sni, hasRewrite, port, statusCode, subscription, hasScript, interface, remotePort
- **loon_request_routing** (readonly) — Group actual requests by host, rule, source and complete policy path. Returns up to 50 routes with sample IDs.
  - args: maxDurationMs, remoteIP, minDownloadBytes, policy, since, url, userAgent, minUploadBytes, type, minDurationMs, hasMitm, script, contentType, until, domainKeyword, source, hasSNI, plugin, domain, status, mitmHost, rule, keyword, rewrite, afterId, sni, hasRewrite, port, statusCode, subscription, hasScript, interface, remotePort
- **loon_request_rematch** (readonly) — Simulate this recorded request against current V2 rules without DNS or network access. Compare the selected policy to the original first path component.
  - args: id*
- **loon_request_impact** (readonly) — Preview a new first local rule against up to 50 filtered records per page. Compare with historical policies, repeat with cursor. No changes or live DNS.
  - args: maxDurationMs, remoteIP, cursor, minDownloadBytes, policy, since, url, userAgent, minUploadBytes, type, minDurationMs, hasMitm, script, contentType, until, domainKeyword, source, hasSNI, plugin, domain, status, mitmHost, rule*, keyword, rewrite, afterId, sni, hasRewrite, port, statusCode, subscription, hasScript, interface, remotePort
- **loon_request_export** (readonly) — Export a page of up to 50 sanitized summaries. Repeat filters with cursor; concatenate content in order. CSV header only on first page.
  - args: maxDurationMs, remoteIP, cursor, minDownloadBytes, policy, since, url, userAgent, minUploadBytes, type, minDurationMs, hasMitm, script, contentType, until, domainKeyword, source, hasSNI, plugin, domain, status, mitmHost, rule, format, keyword, rewrite, afterId, sni, hasRewrite, port, statusCode, subscription, hasScript, interface, remotePort
- **loon_request_curl** (readonly) — Generate a shell-quoted HTTP(S) cURL command. May contain credentials, cookies and URL parameters. No body and no execution.
  - args: id*, modified

## loon_rewrite (4)
- **loon_rewrite_validate** (readonly) — Validate one local Loon rewrite line without applying it. Error offsets use UTF-16.
  - args: rewrite*
- **loon_rewrite_add** (destructive) — Prepend one rewrite. Set temporary=true for this VPN session only, false to save in the active profile. Requires configuration management.
  - args: rewrite*, temporary*
- **loon_rewrite_update** (destructive) — Replace an exact rewrite line in place. Use temporary=true for a VPN session rewrite. Requires configuration management.
  - args: rewrite*, newRewrite*, temporary
- **loon_rewrite_delete** (destructive) — Delete one exact rewrite line. Use temporary=true for a VPN session rewrite. Requires configuration management.
  - args: rewrite*, temporary

## loon_rule (17)
- **loon_rule_match** (readonly) — Simulate V2 rules without sending a request. With no ip, returns needs_dns when necessary unless resolve is true.
  - args: port, protocol, trace, revision, host*, userAgent, srcPort, resolve, ip, url
- **loon_rule_validate** (readonly) — Validate one local rule or a batch without saving. Reports errors by field and duplicate lines in the batch.
  - args: checkDuplicates, checkPolicy, rule, rules
- **loon_rule_list** (readonly) — List active rules or enabled sources. Set includeDisabled=true with source=subscription to list all subscriptions in file order. To inspect a subscription or plugin, specify its source and either name or url.
  - args: includeDisabled, limit, name, offset, source, url
- **loon_rule_add** — Prepend one local rule (rule) or an ordered batch (rules, 1–100 lines, 24 KiB total). All must validate. No FINAL or PROCESS-NAME. Check saved and applied separately. Do not retry if saved.
  - args: rules, rule
- **loon_rule_subscribe** — Download and add a rule subscription at the top of [Remote Rule] in the active profile. Check saved and applied before retrying.
  - args: policy*, tag, url*
- **loon_rule_delete** (destructive) — Delete one local rule or a whole subscription from the active profile. Supply exactly one of rule, name or url. Check saved and applied.
  - args: name, url, rule
- **loon_rule_set_policy** (destructive) — Change the policy of one local rule or a whole subscription in the active profile. Supply policy and exactly one of rule, name or url. Check saved and applied.
  - args: rule, name, url, policy*
- **loon_rule_set_enabled** (destructive) — Set enabled for a rule subscription by name or url. Enabling uses its local cache. Disabling keeps the subscription and its position.
  - args: name, url, enabled*
- **loon_rule_update** (destructive) — Refresh a subscription by name or url. Downloads and publishes rules without changing its enabled state.
  - args: name, url
- **loon_rule_move** (destructive) — Move one local rule (full rule) or subscription (name or url). Position starts at 1 within its section, includes disabled subscriptions and excludes FINAL.
  - args: rule, name, url, position*
- **loon_rule_replace** (destructive) — Replace a unique local rule in place. Supply the full old rule and its replacement.
  - args: rule*, replacement*
- **loon_rule_set_final** (destructive) — Set the fallback policy of the active profile. Creates FINAL if absent.
  - args: policy*
- **loon_rule_info** (readonly) — Inspect one subscription by name or url, including disabled subscriptions. Timestamp refers to the local cache.
  - args: name, url
- **loon_rule_explain** (readonly) — Explain a local rule and nested conditions without saving it.
  - args: rule*
- **loon_rule_search** (readonly) — Search enabled V2 rules by condition substring, type or policy. For name or url also specify source. Use nextOffset to continue.
  - args: offset, source, policy, keyword, limit, type, name, url
- **loon_rule_stats** (readonly) — Count enabled rules by source, type and policy. Optionally scope by source and name or url.
  - args: name, url, source
- **loon_rule_match_batch** (readonly) — Simulate up to 20 requests on the same rule revision. Optionally supply expectedPolicy per request. Only requests with an expectation count toward passed and failed.
  - args: requests*

## loon_script (7)
- **loon_script_validate** (readonly) — Check only the syntax of one Script configuration line. Does not check files or JavaScript. Error offsets use UTF-16.
  - args: script*
- **loon_script_add** (destructive) — Provide code or url for an HTTP script with a local .js name. Set temporary=true for this VPN session only (requires enabled scripting), false to save in the active profile. Requires script management.
  - args: script*, code, url, temporary*
- **loon_script_update** (destructive) — Update one local HTTP script identified by its exact current configuration line. Provide newScript and/or one of code or url. Use temporary=true for session scripts. Supply code and a new unused filename to replace a shared file reference. Requires script mana
  - args: script*, code, newScript, url, temporary
- **loon_script_delete** (destructive) — Delete one local HTTP script by its exact configuration line and remove its JS file unless still referenced. Use temporary=true for session scripts. Requires script management.
  - args: script*, temporary
- **loon_script_set_enabled** (destructive) — Set enabled for one HTTP script by exact configuration line. Set temporary=true for a session script. Does not change global scripting. Use the returned line for later edits.
  - args: script*, enabled*, temporary
- **loon_script_run** (destructive) — Run JavaScript once in the live iOS tunnel with Loon network and persistent storage APIs. Requires script management. Supply code or url, optional argument ($argument), tag and timeout in seconds. Call $done to return a result. For more console logs pass only 
  - args: offset, code, argument, timeout, tag, runId, url
- **loon_script_preview_read** (readonly) — Read a Base64 page of a preview body without running the script again. Pass resultId, direction and nextOffset from _loonBody as offset in bytes. Requires both permissions. Results expire when VPN stops.
  - args: direction*, offset*, resultId*

## loon_status (1)
- **loon_status** (readonly) — Read Loon's current traffic mode, active profile and global policy when applicable.
