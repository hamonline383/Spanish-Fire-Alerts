# Serra FIRMS Hotspot Check (v3)

Satellite-based active-fire detection for **Serra / Náquera / Serra Calderona** (Camp de Túria, Valencia). Queries the **NASA FIRMS** Area API for thermal hotspots from four NRT sensors (VIIRS S-NPP, NOAA-20, NOAA-21 + MODIS) inside a bounding box around home.

**v3 change:** EFFIS WFS cross-check removed. The `ies-ows.jrc.ec.europa.eu/effis` endpoint returned Oracle DB errors on every run across the 2026 fire season and provided no usable data. FIRMS alone is more reliable and sufficient.

## Credential (required)
- `FIRMS_MAP_KEY` — a **free, instant** NASA FIRMS map key.
  - Get it at **https://firms.modaps.eosdis.nasa.gov/api/map_key/** — enter an email, key is issued immediately.
  - Check remaining transactions: `https://firms.modaps.eosdis.nasa.gov/mapserver/mapkey_status/?MAP_KEY=<key>` (5000 req / 10 min — far more than this skill needs).

## How to run (agent workflow)
```
FetchSkillScripts({ skillName: "Serra FIRMS Hotspot Check" })
RunWithCredentials({
  skillName: "Serra FIRMS Hotspot Check",
  command: "python3 $(find skills -name firms_check.py | head -1) --days 2"
})
```
Pure Python standard library — no pip installs needed.

## Options (all optional)
- `--days N` or env `FIRMS_DAYS` — look-back window, 1–10 (default **2**; catches overnight passes).
- `--json` — print only the JSON summary (no human-readable report).
- `FIRMS_BBOX` — `"west,south,east,north"` (default `-0.62,39.58,-0.27,39.83`, covering Serra, Náquera, the Calderona ridge).
- `FIRMS_HOME` — `"lat,lon"` reference for distances (default Serra village `39.6847,-0.4247`).
- `FIRMS_CLOSE_KM` — distance treated as "near home" (default `15`).

## Output
A human-readable report **plus** a final `SUMMARY_JSON: {…}` line. Key JSON fields:

- `status`: `ok` | `no_key` | `invalid_key`
- `total_hotspots`, `close_hotspots` (within `close_km`), `per_sensor` counts, `errors`
- `nearest`: up to 10 detections with `dist_km`, `dir` (compass bearing from Serra), `acq_date`, `acq_time_utc`, `sensor`, `confidence`, `frp_mw`, `daynight`, `lat`, `lon`
- `checked_utc` / `checked_local` (CEST)

No fires → `RESULT: CLEAR` and `total_hotspots: 0`, `errors: []`.

## Interpreting results
- A **hotspot is a thermal anomaly, not a confirmed wildfire** — solar farms, industry, landfills, and agricultural burns can trigger. Cross-check nearest detections against official channels before calling it an active fire.
- **Confidence**: VIIRS = low/nominal/high; MODIS = 0–100%. Higher `frp_mw` = more intense heat. High-confidence + high-FRP + nighttime + close to Serra = strongest signal.
- **Coverage/latency**: VIIRS ≈ 375 m resolution, MODIS ≈ 1 km; several passes per day with multi-hour gaps possible. Supplements, never replaces, official 112 alerts.
- Sensors queried: `VIIRS_SNPP_NRT`, `VIIRS_NOAA20_NRT`, `VIIRS_NOAA21_NRT`, `MODIS_NRT`.

## API reference
- FIRMS Area: `https://firms.modaps.eosdis.nasa.gov/api/area/csv/[MAP_KEY]/[SOURCE]/[west,south,east,north]/[DAY_RANGE]/`
