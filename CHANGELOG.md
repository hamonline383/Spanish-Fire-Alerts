# Changelog

All notable changes to this project will be documented here.

---

## [1.3.0] — 2026-08-04

### Changed

**Model downgraded to Haiku 4.5 + effort:low — ~67% cost reduction**

Sonnet-latest was consuming approximately $8.30/month across ~360 scheduled runs/month (12 runs/day, mix of Level 1 standdowns, Level 2 tripwires, and full morning/evening briefings). The task profile — structured checklist, templated output, fixed data sources — is well-suited to a lighter model.

- `modelId`: `sonnet-latest` → `claude-haiku-4-5-20251001`
- `effort`: `low` (reduces thinking-token budget; no impact on tool execution or output format)
- Estimated monthly cost: ~$8.30 → ~$2.76 (saving ~$5.50/month)
- Validated on two live test runs on a Level 2 day (2026-08-04, Z.2=2 / Z.3=3): FWS calculation correct, Telegram format intact, FIRMS ran cleanly, news and GVA sources loaded.

**AEMET tomorrow forecast — step 2b rewritten**

The previous instruction told the agent to extract a "fire danger" index from the AEMET municipal page and flag if tomorrow was "Muy alto" or "Extremo." No such index exists on that page; the briefing's 👉 Tomorrow line consistently returned "data not retrieved."

Fix:
- Removed the fire-danger-index instruction entirely.
- Step 2b(iv) now explicitly extracts tomorrow's max temperature, wind direction, and wind speed from the **7-day summary table** on the AEMET Serra municipal page (`https://www.aemet.es/en/eltiempo/prediccion/municipios/serra-id46228`). These parameters are reliably present in the page's static HTML (no JS required for the summary row).
- Risk assessment logic: flag ⚠️ if tomorrow shows max temp ≥35°C OR SW/W winds ≥30 km/h.
- Output phrase: "Tomorrow: [temp]°C max, [wind dir] [speed] km/h — [Low/Moderate/Elevated]." If the GVA NivelPreemergenciaList already has a declared tomorrow row (typically available from afternoon of the current day), use that as the authoritative level and add the weather detail alongside it.

**GVA NivelPreemergenciaList — tomorrow-row check added to step 2a**

Step 2a now also checks whether a row for tomorrow has already been declared in the table. The GVA typically publishes the next day's Zona 2 level during the afternoon. When present, it is used as the authoritative tomorrow figure in the briefing and overrides the AEMET weather-parameter inference.

### Files changed
- `examples/serra-naquera/LIVE_MODE_CHECKLIST.md` — steps 2a and 2b updated; step 2 restructured as parallel sub-steps a–d matching production; AEMET PDF reference removed.
- `CHANGELOG.md` — this entry.

---

## [1.2.0] — 2026-08-01

### Changed

**FIRMS skill upgraded to v3 — EFFIS WFS permanently removed**

The EU EFFIS WFS endpoint (`ies-ows.jrc.ec.europa.eu/effis`) failed on every production run throughout the 2026 fire season with Oracle DB errors, and never returned usable data. It has been removed from the skill rather than preserved as a failing optional path.

- `skills/firms-hotspot-check/firms_check.py` — v1 → v3: EFFIS code removed; `FIRMS_BASE` constant rename; User-Agent bumped to `SerraFireWatch/3.0`; cleaner section structure and output headers.
- `skills/firms-hotspot-check/SKILL.md` — documentation synced with v3 runtime behaviour (EFFIS section removed; updated run instructions and `SUMMARY_JSON` field list).
- `examples/serra-naquera/SYSTEM_PROMPT.md` — production prompt updated: EFFIS references removed from satellite source; **Language section added** (English-only output rule); **AEMET weather section expanded** (SW/W wind directional risk for Serra valley, dry-storm/DANA alerts, temperature+humidity as independent risk factors, IPIF index, tomorrow's forecast flag); **briefing structure updated** to include a Weather & fire conditions section (#3) and CV-25/CV-50 road-closure watch; level descriptions now use 🟢/🟡/🔴 emojis with English descriptions.
- `docs/DATA_SOURCES.md` — EFFIS removed from universal sources list; Serra satellite line updated to FIRMS-only v3; weather and yesterday-delta notes added.

---

## [1.1.0] — 2026-07-22

### Fixed

**Scheduled Telegram briefings silently dropped when live-mode ticks run in an interactive thread** ([#bug-delivery])

After an agent configuration change made during an active conversation, Hyperagent's live-mode scheduler can silently rebind subsequent ticks from a dedicated background thread to the owner's interactive thread. In this state, `ReportAliveStatus(status: "alert")` returns `ok: true` — the tick reports success — but the platform's automatic alert-push to the configured `deliveryTarget` never fires. The agent appears healthy in the execution history; the user simply never receives anything.

Discovered after two full days of missed morning and evening briefings despite `deliveryChannel: "telegram"`, `deliveryTarget`, and the "let the agent make integration writes on its own" toggle all correctly set.

**Root-cause evidence:**
- `GetAgentExecutionHistory` showed a clean threadId boundary: all ticks before the config-change session ran in a dedicated background thread; all ticks after ran in the interactive owner thread.
- A skipped tick and cadence re-anchoring at the boundary confirmed the live-mode schedule was torn down and rebuilt, not merely relabelled.
- `TelegramGetChatHistory` for the delivery target returned an empty store even after confirmed successful direct bot sends — suggesting the platform's automatic delivery mapping and the direct Bot API path are separate mechanisms.
- A third candidate cause: `ReportAliveStatus` with `severity: "info"` may be treated as non-notifying by the platform's push layer, silently suppressing all routine (non-critical) briefings regardless of thread.

None of these root causes can be definitively resolved from user-facing tooling alone; the fix below routes around all three simultaneously.

**Fix — self-send delivery override:**

A new **STEP 6** has been added to `agent/LIVE_MODE_CHECKLIST.md` (and reflected in `examples/serra-naquera/LIVE_MODE_CHECKLIST.md`). Whenever the agent composes a briefing or alert it intends to deliver, it:
1. Calls `ReportAliveStatus` as normal (unchanged).
2. **Also** explicitly sends the same content via `ExecuteIntegration → TelegramSendMessage` to the configured `chatId`.

This second send uses the direct Bot API path — the same mechanism that works reliably in interactive sessions — and is independent of the platform's automatic push routing. If this send fails, the agent reports `severity: "error"` so the failure surfaces rather than being swallowed.

The override is marked **temporary**, pending a platform-side fix from Support. Once the underlying thread-rebinding or delivery-mapping issue is resolved, STEP 6 can be removed and delivery can rely on the standard `ReportAliveStatus` path again.

**Workaround for users who hit this:**
If your scheduled briefings stopped arriving after you made a config change during an active conversation:
1. Check `GetAgentExecutionHistory` — if `threadId` changed at the boundary of a config session, this is the same bug.
2. Add STEP 6 to your live-mode checklist as described below.
3. Report to Hyperagent Support with the evidence above; they can confirm whether thread-rebinding is the cause and re-pin the schedule to a fresh dedicated thread.

---

### Added
- `CHANGELOG.md` (this file)
- STEP 6 — delivery override — in `agent/LIVE_MODE_CHECKLIST.md`
- Known-issue note on thread-rebinding in `agent/HYPERAGENT_SETUP.md`

---

## [1.0.0] — 2026-07-18

### Initial release

- Serra & Náquera working example (PREVIFOC Zona 2, Comunitat Valenciana)
- Parameterized system-prompt and live-mode checklist templates
- NASA FIRMS satellite hotspot check skill
- `docs/REGIONAL_SYSTEMS.md` covering Valencia, Andalucía, Catalunya, Galicia
- MIT licence
