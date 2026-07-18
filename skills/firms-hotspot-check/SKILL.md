# FIRMS Hotspot Check

Satellite-based active-fire detection. Queries the **NASA FIRMS** (Fire Information for Resource Management System) Area API for thermal "hotspots" from the VIIRS and MODIS satellites inside a bounding box. It's an **objective cross-check** for "is anything burning near us?" — independent of any government portal, press account, or social media, and it works **anywhere on Earth**, not just Spain.

Every parameter below is an environment variable — no code changes needed to point this at your own area. The defaults shown are the shipped **Serra / Náquera** example (see `../../examples/serra-naquera/`); fill in your own per `../../CONFIGURATION.md`.

## Credential (required)
- `FIRMS_MAP_KEY` — a **free, instant** NASA FIRMS map key.
  - Get it at **https://firms.modaps.eosdis.nasa.gov/api/map_key/** — enter an email address, the key is issued immediately (no approval wait, no cost).
  - Add it to this skill's credentials in the skill card. It's injected as the env var `FIRMS_MAP_KEY` at runtime.
  - Check remaining transactions any time: `https://firms.modaps.eosdis.nasa.gov/mapserver/mapkey_status/?MAP_KEY=<key>` (limit is 5000 requests / 10 min — far more than this skill needs).

## How to run (agent workflow, e.g. inside Hyperagent)
```
FetchSkillScripts({ skillName: "FIRMS Hotspot Check" })
RunWithCredentials({
  skillName: "FIRMS Hotspot Check",
  command: "python3 skills/firms-hotspot-check/firms_check.py --days 2"
})
```

## How to run (standalone, anywhere)
```
FIRMS_MAP_KEY=your_key_here python3 firms_check.py --days 2
```
Pure Python standard library — no pip installs needed.

## Options (all optional)
- `--days N` or env `FIRMS_DAYS` — look-back window, 1–10 (default **2**; catches overnight passes). Larger ranges cost more transactions.
- `--json` — print only the JSON summary.
- `FIRMS_BBOX` — `"west,south,east,north"` (default `-0.62,39.58,-0.27,39.83`, covering Serra, Náquera, the Calderona ridge and nearby Camp de Túria — **change this for your own area**).
- `FIRMS_HOME` — `"lat,lon"` reference for distances (default Serra village `39.6847,-0.4247`).
- `FIRMS_CLOSE_KM` — distance treated as "near home" (default `15`).

## Output
A human-readable report **plus** a final `SUMMARY_JSON: {…}` line for programmatic use. Key JSON fields:
- `status`: `ok` | `no_key` | `invalid_key`
- `total_hotspots`, `close_hotspots` (within `close_km`), `per_sensor` counts, `errors`
- `nearest`: up to 10 detections, each with `dist_km`, `dir` (compass bearing from home point), `acq_date`, `acq_time_utc`, `sensor`, `confidence`, `frp_mw` (fire radiative power), `daynight`, `lat`, `lon`
- `checked_utc` / `checked_local` timestamps

**No fires →** `RESULT: CLEAR` and `total_hotspots: 0`. That's the good-news case.

## Interpreting results (important — read before wiring this into any alert)
- A **hotspot is a thermal anomaly, not a confirmed wildfire.** Solar farms, industry, landfills, and legal agricultural burns can trigger detections. Always **cross-check the nearest hotspots against official channels / news** before calling it an active fire.
- **Confidence**: VIIRS = low/nominal/high; MODIS = 0–100%. Higher `frp_mw` = more intense heat. A high-confidence, high-FRP nighttime detection close to home is the strongest signal.
- **Coverage/latency**: VIIRS ≈ 375 m resolution, MODIS ≈ 1 km; satellites pass a few times per day, so there can be multi-hour gaps. This **supplements, never replaces** official emergency alerts and local evacuation notices.
- Sensors queried: `VIIRS_SNPP_NRT`, `VIIRS_NOAA20_NRT`, `VIIRS_NOAA21_NRT`, `MODIS_NRT` (LANDSAT NRT is US/Canada-only, so excluded).

## API reference
- Area endpoint: `https://firms.modaps.eosdis.nasa.gov/api/area/csv/[MAP_KEY]/[SOURCE]/[west,south,east,north]/[DAY_RANGE]/[optional YYYY-MM-DD]`
- Invalid key → HTTP 400/401 body `Invalid MAP_KEY.` (the script detects and reports this clearly).
