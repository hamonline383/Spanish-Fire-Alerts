# Spanish Fire Alerts 🔥

A **configurable template** for hyperlocal, source-cited wildfire-risk watches, anywhere in Spain — built as a [Hyperagent](https://hyperagent.com) "named agent." It reads your region's official forest-fire danger portal, cross-checks NASA satellite hotspot data and local news, and writes a calm, plain-English morning briefing. No guessing, no alarmism — if a source fails to load, it says so instead of inventing a number.

Spain doesn't have one national forest-fire alert system — every comunidad autónoma runs its own (Valencia's PREVIFOC, Andalucía's Plan INFOCA, Catalunya's Pla Alfa, Galicia's PLADIGA/IRDI, and more), each with different level scales and terminology. This repo is built around that reality: **location and alert-type/region are both meant to be configured**, not hardcoded. It ships with a real, working example — Serra & Náquera (Camp de Túria, Comunitat Valenciana) — so you can see the pattern filled in before filling in your own.

## What it produces each run
Today's official regional risk level, whether that's changed since yesterday, what's actually banned today in plain language (burning bans, park closures), a NASA FIRMS check for active thermal hotspots nearby, a scan of local news for named incidents, and a plain statement of which sources loaded and which didn't.

## What's in here

| Path | What it is |
|---|---|
| `CONFIGURATION.md` | **Start here.** The master list of what to fill in: your location, your region's alert system, your news sources, your delivery channel. |
| `agent/SYSTEM_PROMPT.md` | The generic, parameterized system prompt — `{{PLACEHOLDER}}` fields, fill in per `CONFIGURATION.md`. |
| `agent/LIVE_MODE_CHECKLIST.md` | The generic, parameterized scheduling logic (cost-aware: full briefing once a day, adaptive checks the rest of the time, stand down on low-risk days). |
| `agent/HYPERAGENT_SETUP.md` | Step-by-step: fill in the template and rebuild it as a Hyperagent agent. |
| `examples/serra-naquera/` | The **real, filled-in, currently-running** example for Serra & Náquera — copy these two files as-is if that's literally your area, or use them as a worked reference while filling in your own. |
| `skills/firms-hotspot-check/` | Standalone Python script (standard library only) that queries NASA FIRMS for satellite fire-hotspot detections in a bounding box. Fully parameterized by env vars — works anywhere on Earth. |
| `docs/REGIONAL_SYSTEMS.md` | What's known about each comunidad autónoma's own forest-fire alert system — a starting point, not an exhaustive or legal reference. |
| `docs/DATA_SOURCES.md` | The full source list behind the Serra/Náquera example, in trust order, plus the parts of the source stack (AEMET, NASA FIRMS, 112) that are the same everywhere in Spain. |

## Two ways to use this

### 1. Rebuild it as a Hyperagent agent — no code required
Fill in `CONFIGURATION.md` for your area and region, then follow **[`agent/HYPERAGENT_SETUP.md`](agent/HYPERAGENT_SETUP.md)**.

Shortcut: paste this whole repo (or just `CONFIGURATION.md` + `agent/` + `skills/`) into a new Hyperagent thread and ask the assistant to fill it in and build the agent for you — Hyperagent assistants can create agents and skills directly from a spec like this one.

### 2. Take the pieces, build whatever you want
Everything here is MIT-licensed. Useful on its own:
- `firms_check.py` — run it as a cron job, wire it into Slack/Discord/a spreadsheet, whatever. Plain Python, no dependencies, area/home-point/threshold are all environment variables.
- The source-hierarchy and "translate the official level into what's actually banned today" pattern — reusable for any hyperlocal civic-alerting bot, regardless of framework or country.

## Disclaimer
This is an **awareness tool, not an emergency alert system**. It can be wrong, a source can be down, and satellite hotspots are thermal anomalies, not confirmed fires. In an active or fast-moving incident, always defer to your local emergency services (in Spain: **112**) and official evacuation notices.

## License
MIT — see [`LICENSE`](LICENSE). Do whatever you want with it; attribution appreciated but not required.
