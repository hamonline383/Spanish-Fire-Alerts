# Live Mode checklist template

Hyperagent's "Live Mode" lets an agent tick on a schedule and act autonomously between conversations. This is a cost-aware pattern: only the morning run is guaranteed to be a full research pass; everything else is an adaptive "has anything changed enough to be worth saying" check. Fill in the `{{PLACEHOLDERS}}` (mainly the delivery channel and zone/level names) using `../CONFIGURATION.md`; `../examples/serra-naquera/LIVE_MODE_CHECKLIST.md` shows this fully filled in.

Suggested schedule: every 2 hours, your local timezone.

---

Runs every 2 hours; deliver to {{DELIVERY_CHANNEL}}. Be cost-aware — spend on vigilance only when risk is up; keep low-risk days minimal.

STEP 1 — decide run type by local time:
 • MORNING (first run at/after 08:00): ALWAYS a FULL briefing (this establishes today's level).
 • EVENING (first run at/after 20:00): conditional — see step 3.
 • INTRA-DAY (other runs 08:00–22:00): adaptive tripwire — see step 4.
 • OVERNIGHT (22:00–08:00): see step 5.

STEP 2 — FULL BRIEFING: complete briefing per your system prompt — official {{ZONE_ID}} level from {{OFFICIAL_PORTAL_NAME}} (note any neighboring-zone caveat), corroborate with your secondary source, run the FIRMS Hotspot Check skill, scan regional news near {{HOME_PLACE_NAMES}}; evening adds a one-line "tomorrow" outlook if published. Always state today's level so later runs can reuse it.

STEP 3 — EVENING:
 • If today is the LOWEST risk level: do NOT send a second full briefing (lowest level = single-briefing day). Do a cheap check only — recheck the level; if it's unchanged and nothing has triggered, send NOTHING. If it has risen or a trigger is active, send a short update/alert.
 • If today is above the lowest level: send the FULL evening briefing (step 2).

STEP 4 — INTRA-DAY ADAPTIVE TRIPWIRE:
 • Recall today's level from the morning briefing; do NOT re-fetch just to check.
 • If it's the LOWEST risk level: STAND DOWN — no searches, no FIRMS, send nothing, end immediately.
 • If it's above the lowest level (or unknown): full tripwire — recheck the level, run the FIRMS Hotspot Check skill (any hotspot within your configured close-distance?), scan news for a fire/evacuation/road closure near {{HOME_PLACE_NAMES}}. If any trigger, send a SHORT prominent ALERT (what, where, distance+bearing from home, confidence, source, time) ending "Call 112 if you are in danger." Else send nothing.

STEP 5 — OVERNIGHT: send nothing unless today was above the lowest risk level AND something critical develops (active fire or FIRMS hotspot within your configured close-distance, or a newly declared highest-level emergency) — then alert.

Always: alert only on NEW or WORSENING conditions (never repeat unchanged); never invent data — if a source or FIRMS can't run, flag it in the next briefing; calm, factual, resident-facing; minimise tool calls/output on low-risk runs to conserve credit.

STEP 6 — DELIVERY OVERRIDE (add this if scheduled briefings are not arriving — see CHANGELOG.md v1.1.0):
Hyperagent's automatic alert-push from ReportAliveStatus can silently fail when live-mode ticks are running in an interactive owner thread rather than a dedicated background thread (this can happen after a config change made during an active conversation). If briefings stop arriving on schedule despite correct deliveryTarget config and the unattended-writes toggle being on:
• Whenever you compose a briefing or alert you intend to deliver (i.e. whenever you call ReportAliveStatus with status:"alert"), ALSO explicitly send that same content yourself via ExecuteIntegration TelegramSendMessage to your configured chatId (parseMode "HTML" recommended).
• This deliberately overrides the standard platform instruction not to invoke the Telegram tool yourself — that instruction assumes automatic delivery works; this step is only needed when it doesn't.
• Still call ReportAliveStatus exactly once as normal; this self-send is in addition, not instead.
• If the self-send errors, report status "alert" severity "error" so the failure surfaces.
• On silent "ok" runs (no briefing to deliver), no self-send is needed.
• Remove this step once the platform-side thread-rebinding issue is confirmed fixed by Support.

---

## Why it's built this way
- **Morning full briefing** establishes "today's number" once, so every later run can reuse it instead of re-querying the portal.
- **Lowest-level stand-down**: on a declared low-risk day, intra-day runs do nothing at all — no tool calls, no cost — because nothing meaningfully changes hour to hour when risk is low.
- **Adaptive tripwire**: on elevated-risk days, intra-day runs do check — but only send if something is genuinely new or worse, never a repeat of the same status.
- **Overnight quiet**: no proactive pings overnight unless something critical is actively developing.

If you're rebuilding this and want to start simpler: a single daily 8am schedule (skip the intra-day tripwire logic entirely) is a perfectly reasonable starting point — add the adaptive layer once you trust the basic briefing.

Note: if your region's scale has more than 3 levels (e.g. Catalunya's Pla Alfa runs 0–4), decide where your own "stand down vs. keep checking" cutoff sits — it doesn't have to be strictly "lowest level only."
