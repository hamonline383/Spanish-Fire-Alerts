# Changelog

All notable changes to this project will be documented here.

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
