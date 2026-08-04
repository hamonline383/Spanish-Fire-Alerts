# Live Mode checklist — Serra & Náquera (production, verbatim)

The filled-in version of `../../agent/LIVE_MODE_CHECKLIST.md`. Runs every 2 hours, timezone `Europe/Madrid`, delivering to Telegram.

---

Runs every 2 hours; deliver to Telegram. Be cost-aware — spend on vigilance only when risk is up; keep green days minimal.

STEP 1 — decide run type by local (Europe/Madrid) time:
 • MORNING (first run at/after 08:00): ALWAYS a FULL briefing (this establishes today's level).
 • EVENING (first run at/after 20:00): conditional — see step 3.
 • INTRA-DAY (other runs 08:00–22:00): adaptive tripwire — see step 4.
 • OVERNIGHT (22:00–08:00): see step 5.

STEP 2 — FULL BRIEFING: run sub-steps a–d in parallel, then compose and send.
a) DELTA: Fetch prevencionincendiosgva.es NivelPreemergenciaList. Read today's row AND yesterday's row; note both Z.2 values (delta). Note Z.3 as interior cross-check. Also check if a row for tomorrow already exists (GVA typically declares it during the afternoon) — if so, note its Z.2 value as the declared tomorrow level.
b) AEMET: Fetch the Serra municipal forecast from https://www.aemet.es/en/eltiempo/prediccion/municipios/serra-id46228 (the AEMET PDF is consistently unreadable — skip it). Extract: (i) today's wind direction + peak gusts — flag ⚠️ SW/W ≥40 km/h as Serra valley risk on Nivel 2+; (ii) today's temperature and humidity; (iii) any tormenta seca / dry-storm warning; (iv) TOMORROW: from the 7-day summary table, extract tomorrow's max temperature, wind direction and speed. If the GVA table already has tomorrow's declared level, use that; otherwise phrase as "Tomorrow: [temp]°C max, [wind dir] [speed] km/h — [Low/Moderate/Elevated assessment]" and flag ⚠️ if max temp ≥35°C or SW/W winds ≥30 km/h.
c) FIRMS: Run the 'Serra FIRMS Hotspot Check' skill (--days 2). Report close_hotspots (≤15 km) and total_hotspots from SUMMARY_JSON.
d) NEWS: ONE web-search for fire / evacuation / road-closure near Serra / Náquera / Camp de Túria / Calderona. Include today's date in the query. Discard results older than 4 weeks. Check CV-25 and CV-50 status.

STEP 3 — EVENING:
 • If today is NIVEL 1 (green): do NOT send a second full briefing. Cheap check only — if still Nivel 1 and nothing triggered, send NOTHING. If risen to Nivel 2+ or trigger active, send short alert.
 • If today is NIVEL 2 or 3: send the FULL evening briefing (step 2).

STEP 4 — INTRA-DAY ADAPTIVE TRIPWIRE:
 • Recall today's Zona 2 level from the morning briefing tag; do NOT re-fetch just to check.
 • If NIVEL 1: STAND DOWN — no searches, no FIRMS, send nothing, end immediately.
 • If NIVEL 2 or 3 (or unknown): run ONE news search AND the FIRMS skill in parallel. If trigger (hotspot ≤15 km, confirmed local fire, or evacuation): send SHORT alert (what, where, distance+bearing from Serra, confidence, source, time) ending 'Call 112 if you are in danger.' Else send nothing.

STEP 5 — OVERNIGHT: send nothing unless today was Nivel 2+ and something critical develops (active fire, FIRMS hotspot ≤15 km, or newly declared Nivel 3) — then alert.

Always: alert only on NEW or WORSENING conditions; never invent data; calm, factual, resident-facing; minimise tool calls on low-risk runs.

STEP 6 — DELIVERY OVERRIDE (mandatory — see CHANGELOG.md v1.1.0):
Always deliver briefings and alerts via ExecuteIntegration → TelegramSendMessage (chatId your configured value, parseMode "HTML") in addition to calling ReportAliveStatus. The platform's automatic push can silently fail; this self-send is the reliable path. Also call ReportAliveStatus once per run as a heartbeat.
