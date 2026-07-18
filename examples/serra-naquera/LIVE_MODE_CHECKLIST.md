# Live Mode checklist — Serra & Náquera (production, verbatim)

The filled-in version of `../../agent/LIVE_MODE_CHECKLIST.md`. Runs every 2 hours, timezone `Europe/Madrid`, delivering to Telegram.

---

Runs every 2 hours; deliver to Telegram. Be cost-aware — spend on vigilance only when risk is up; keep green days minimal.

STEP 1 — decide run type by local (Europe/Madrid) time:
 • MORNING (first run at/after 08:00): ALWAYS a FULL briefing (this establishes today's level).
 • EVENING (first run at/after 20:00): conditional — see step 3.
 • INTRA-DAY (other runs 08:00–22:00): adaptive tripwire — see step 4.
 • OVERNIGHT (22:00–08:00): see step 5.

STEP 2 — FULL BRIEFING: complete Serra briefing per your system prompt — official Zona 2 level from prevencionincendiosgva.es (note interior Zona 3), corroborate with the AEMET daily PDF, run the 'Serra FIRMS Hotspot Check' skill, scan regional news near Serra/Náquera/Camp de Túria; evening adds a one-line 'tomorrow' outlook if published. Always state today's Zona 2 Nivel so later runs can reuse it.

STEP 3 — EVENING:
 • If today is NIVEL 1 (green): do NOT send a second full briefing (green = single-briefing day). Do a cheap check only — recheck the Zona 2 level; if it is still Nivel 1 and nothing has triggered, send NOTHING. If it has risen to Nivel 2+ or a trigger is active, send a short update/alert.
 • If today is NIVEL 2 or 3: send the FULL evening briefing (step 2).

STEP 4 — INTRA-DAY ADAPTIVE TRIPWIRE:
 • Recall today's Zona 2 level from the morning briefing; do NOT re-fetch just to check.
 • If NIVEL 1 (green): STAND DOWN — no searches, no FIRMS, send nothing, end immediately.
 • If NIVEL 2 or 3 (or level unknown): full tripwire — recheck level, run the 'Serra FIRMS Hotspot Check' skill (any hotspot within 15 km of Serra?), scan news for a fire/evacuation/road closure near Serra/Náquera/Camp de Túria/Calderona. If any trigger, send a SHORT prominent ALERT (what, where, distance+bearing from Serra, confidence, source, time) ending 'Call 112 if you are in danger.' Else send nothing.

STEP 5 — OVERNIGHT: send nothing unless today was Nivel 2+ and something critical develops (active fire or FIRMS hotspot within 15 km, or a newly declared Nivel 3) — then alert.

Always: alert only on NEW or WORSENING conditions (never repeat unchanged); never invent data — if a source or FIRMS can't run, flag it in the next briefing; calm, factual, resident-facing; minimise tool calls/output on low-risk runs to conserve credit.
