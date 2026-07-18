# Configuration — fill this in before you build

`agent/SYSTEM_PROMPT.md` and `agent/LIVE_MODE_CHECKLIST.md` are templates with `{{PLACEHOLDER}}` fields. This doc walks through every field, in the order you'll actually need to research them, using the shipped **Serra & Náquera** example as a worked reference. See `examples/serra-naquera/` for what these look like fully filled in.

## A. Location

| Placeholder | What it means | Serra/Náquera value |
|---|---|---|
| `{{AGENT_NAME}}` | What you're calling this watch | Serra Fire Watch |
| `{{HOME_PLACE_NAMES}}` | The place(s) you're watching, as people actually say them | Serra and Náquera |
| `{{REGION_DESCRIPTION}}` | The comarca/district-level description | the Camp de Túria comarca of Valencia province |
| `{{COMUNIDAD_AUTONOMA}}` | The comunidad autónoma | Comunitat Valenciana |
| `{{AUDIENCE_DESCRIPTION}}` | Who's receiving this | one trusted resident |
| `{{LANGUAGE}}` | Language for the briefing | English (the reference example runs in English even though sources are Spanish/Valencian — set to Spanish/Catalan/etc. if you want the briefing itself in that language) |

For the satellite check (`skills/firms-hotspot-check/`), set as environment variables on the skill (not in the prompt):
- `FIRMS_BBOX` — `"west,south,east,north"` bounding box around your area. Ask any mapping tool for the bounding box of your town plus a margin, or ask an LLM: "give me a bounding box (west,south,east,north) covering \[town\] with roughly a 15km margin."
- `FIRMS_HOME` — `"lat,lon"` of your reference point.
- `FIRMS_CLOSE_KM` — distance you'd consider "close to home" (Serra/Náquera uses `15`).

## B. Alert type / regional system — the part that actually varies

This is the important one. **Spain has no single forest-fire alert scale** — every comunidad autónoma runs its own plan. Before writing the prompt's "Sources" and "Interpreting the alert level" sections:

1. Check `docs/REGIONAL_SYSTEMS.md` — Valencia, Andalucía, Catalunya, and Galicia are already documented there.
2. If your region isn't listed, search "[tu comunidad autónoma] plan incendios forestales nivel de preemergencia" and identify:
   - `{{ALERT_SYSTEM_NAME}}` — the plan's actual name (e.g. "PREVIFOC", "Plan INFOCA", "Pla Alfa")
   - `{{OFFICIAL_PORTAL_NAME}}` / `{{OFFICIAL_PORTAL_URL}}` — who publishes the daily/seasonal level, and where
   - `{{ZONE_ID}}` / `{{ZONE_DESCRIPTION}}` — if the region is divided into zones, which one covers you
   - The level scale itself — how many levels, what each is called, what color (if any), and **what each level actually restricts** (this is what makes the briefing useful, not just a number)
3. Fill in the "Interpreting the alert level" section of `agent/SYSTEM_PROMPT.md` with a real table for your region's scale — don't assume the Valencia 1/2/3 mapping applies; Catalunya's Pla Alfa runs 0–4, for example, and Galicia runs a forecast index separate from an incident-severity level.
4. Consider adding your region's system to `docs/REGIONAL_SYSTEMS.md` once you've confirmed it, so the next person starting from your comunidad autónoma doesn't have to redo this research.

These two layers are the **same everywhere in Spain** and don't need regional research:
- **AEMET** (aemet.es) — national meteorological warnings (avisos), standardized verde/amarillo/naranja/rojo.
- **NASA FIRMS / EU EFFIS** — global satellite hotspot data (just change the bounding box, see part A).

## C. Local news

`{{LOCAL_NEWS_OUTLETS}}` — 2-4 outlets that actually cover your area fast (regional papers and radio beat national outlets for a specific incident). Serra/Náquera's example uses Levante-EMV, Europa Press, València Plaza, Cadena SER.

## D. Delivery channel

The reference example delivers to Telegram. Slack, email, or a public webpage are all viable — see the main Hyperagent product's invocation options. If you change this, update the one line in `agent/LIVE_MODE_CHECKLIST.md` that says "deliver to Telegram."

## E. What NOT to change

The **Ethos** section at the bottom of `agent/SYSTEM_PROMPT.md` — calm, factual, admits when a source failed instead of guessing, treats satellite hotspots as anomalies-not-confirmed-fires, always defers to official emergency services (112 in Spain, unchanged regardless of region) — is the actual point of this project. Keep it no matter what else you fill in.
