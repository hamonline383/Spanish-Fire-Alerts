#!/usr/bin/env python3
"""
Serra Fire Watch — NASA FIRMS satellite fire check (v3).

v3 change vs v2: EFFIS WFS cross-check removed. The EFFIS WFS endpoint
(ies-ows.jrc.ec.europa.eu/effis) returned Oracle DB errors on every run
across the 2026 fire season and never provided usable data. FIRMS (four
VIIRS + MODIS sensors) is the sole satellite source; it was always primary
and remains reliable.

Queries NASA FIRMS (VIIRS/MODIS) for active-fire hotspots within a bounding
box around Serra / Naquera (Serra Calderona, Camp de Turia, Valencia, Spain).

Auth: needs a free NASA FIRMS MAP_KEY, injected as env var FIRMS_MAP_KEY.
Get one at: https://firms.modaps.eosdis.nasa.gov/api/map_key/

Usage:
    FIRMS_MAP_KEY=xxxx python3 firms_check.py [--days N] [--json]

Env overrides (all optional):
    FIRMS_MAP_KEY   (required) the NASA FIRMS map key
    FIRMS_DAYS      day look-back range 1-10 (default 2)
    FIRMS_BBOX      "west,south,east,north" (default Serra/Calderona box)
    FIRMS_HOME      "lat,lon" reference point for distances (default Serra)
    FIRMS_CLOSE_KM  distance (km) treated as "near home" (default 15)
"""
import os, sys, csv, io, json, math, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta

# ---- Config / defaults --------------------------------------------------------
FIRMS_BASE = "https://firms.modaps.eosdis.nasa.gov"

# NRT sensors for this area (LANDSAT NRT is US/Canada only, excluded)
SENSORS = ["VIIRS_SNPP_NRT", "VIIRS_NOAA20_NRT", "VIIRS_NOAA21_NRT", "MODIS_NRT"]

# Tight FIRMS box: Serra + Naquera + Calderona ridge
DEFAULT_BBOX     = "-0.62,39.58,-0.27,39.83"
DEFAULT_HOME     = (39.6847, -0.4247)  # Serra village centre (lat, lon)
DEFAULT_CLOSE_KM = 15.0
MADRID           = timezone(timedelta(hours=2))  # CEST (summer UTC+2)


# ---- Geometry helpers ---------------------------------------------------------
def getenv_float_pair(name, default):
    v = os.environ.get(name)
    if not v:
        return default
    try:
        a, b = v.split(",")[:2]
        return (float(a), float(b))
    except Exception:
        return default


def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def bearing_compass(lat1, lon1, lat2, lon2):
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(math.radians(lat2))
    x = math.cos(math.radians(lat1)) * math.sin(math.radians(lat2)) - \
        math.sin(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.cos(dl)
    brng = (math.degrees(math.atan2(y, x)) + 360) % 360
    dirs = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
            "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
    return dirs[int((brng + 11.25) // 22.5) % 16]


def conf_label(instrument, raw):
    raw = (raw or "").strip()
    if instrument.upper().startswith("VIIRS"):
        return {"l": "low", "n": "nominal", "h": "high"}.get(raw.lower(), raw or "?")
    try:
        n = int(float(raw))
        return f"{n}% ({'high' if n >= 80 else 'nominal' if n >= 30 else 'low'})"
    except Exception:
        return raw or "?"


# ---- Network helpers ----------------------------------------------------------
def fetch(url, timeout=45):
    req = urllib.request.Request(
        url, headers={"User-Agent": "SerraFireWatch/3.0 (+fire-check)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace"), r.status


def die(msg, code=2, payload=None):
    print(msg)
    if payload is not None:
        print("SUMMARY_JSON: " + json.dumps(payload))
    sys.exit(code)


# ---- Main --------------------------------------------------------------------
def main():
    # Parse CLI args
    days = int(os.environ.get("FIRMS_DAYS", "2"))
    if "--days" in sys.argv:
        try:
            days = int(sys.argv[sys.argv.index("--days") + 1])
        except Exception:
            pass
    days = max(1, min(10, days))
    want_json_only = "--json" in sys.argv

    bbox     = os.environ.get("FIRMS_BBOX", DEFAULT_BBOX)
    home     = getenv_float_pair("FIRMS_HOME", DEFAULT_HOME)
    close_km = float(os.environ.get("FIRMS_CLOSE_KM", DEFAULT_CLOSE_KM))

    key = os.environ.get("FIRMS_MAP_KEY", "").strip()
    if not key:
        die(
            "ERROR: FIRMS_MAP_KEY is not set. Get a free key at "
            "https://firms.modaps.eosdis.nasa.gov/api/map_key/ "
            "and add it to this skill's credentials.",
            code=2, payload={"status": "no_key"},
        )

    now_utc = datetime.now(timezone.utc)
    detections, per_sensor, errors = [], {}, []

    # ---- FIRMS query ---------------------------------------------------------
    for src in SENSORS:
        url = f"{FIRMS_BASE}/api/area/csv/{key}/{src}/{bbox}/{days}"
        try:
            body, _ = fetch(url)
        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", "replace")
            except Exception:
                pass
            if "Invalid MAP_KEY" in body or e.code in (400, 401):
                die(
                    "ERROR: NASA FIRMS rejected the key (Invalid MAP_KEY). "
                    "Verify at https://firms.modaps.eosdis.nasa.gov/api/map_key/",
                    code=3, payload={"status": "invalid_key"},
                )
            errors.append(f"{src}: HTTP {e.code}")
            per_sensor[src] = "error"
            continue
        except Exception as e:
            errors.append(f"{src}: {e.__class__.__name__}")
            per_sensor[src] = "error"
            continue

        b = body.strip()
        if b.startswith("Invalid MAP_KEY"):
            die(
                "ERROR: NASA FIRMS rejected the key. "
                "Verify at https://firms.modaps.eosdis.nasa.gov/api/map_key/",
                code=3, payload={"status": "invalid_key"},
            )
        if b and "," not in b.splitlines()[0]:
            errors.append(f"{src}: {b[:80]}")
            per_sensor[src] = "error"
            continue

        rows = list(csv.DictReader(io.StringIO(body)))
        per_sensor[src] = len(rows)
        for row in rows:
            try:
                lat = float(row.get("latitude"))
                lon = float(row.get("longitude"))
            except Exception:
                continue
            instr = row.get("instrument") or ("MODIS" if "MODIS" in src else "VIIRS")
            dist = haversine_km(home[0], home[1], lat, lon)
            detections.append({
                "lat":          round(lat, 4),
                "lon":          round(lon, 4),
                "dist_km":      round(dist, 1),
                "dir":          bearing_compass(home[0], home[1], lat, lon),
                "acq_date":     row.get("acq_date", ""),
                "acq_time_utc": row.get("acq_time", ""),
                "sensor":       src.replace("_NRT", ""),
                "instrument":   instr,
                "confidence":   conf_label(instr, row.get("confidence")),
                "frp_mw":       row.get("frp", ""),
                "daynight":     row.get("daynight", ""),
            })

    detections.sort(key=lambda d: d["dist_km"])
    close = [d for d in detections if d["dist_km"] <= close_km]

    # ---- Build SUMMARY_JSON --------------------------------------------------
    summary = {
        "status":         "ok",
        "checked_utc":    now_utc.strftime("%Y-%m-%d %H:%M UTC"),
        "checked_local":  now_utc.astimezone(MADRID).strftime("%Y-%m-%d %H:%M CEST"),
        "bbox_wsen":      bbox,
        "home_latlon":    list(home),
        "day_range":      days,
        "total_hotspots": len(detections),
        "close_hotspots": len(close),
        "close_km":       close_km,
        "per_sensor":     per_sensor,
        "errors":         errors,
        "nearest":        detections[:10],
    }

    if want_json_only:
        print(json.dumps(summary, indent=2))
        return

    # ---- Human-readable report -----------------------------------------------
    print("Serra Fire Watch v3 — FIRMS satellite check")
    print("Serra / Naquera / Calderona  (Camp de Turia, Valencia, Spain)")
    print(f"Checked: {summary['checked_local']}  ({summary['checked_utc']})")
    print(f"FIRMS area (W,S,E,N): {bbox}  |  ref: Serra {home[0]},{home[1]}  |  last {days} day(s)")
    print("FIRMS sensors: " + ", ".join(f"{k}={v}" for k, v in per_sensor.items()))
    if errors:
        print("Errors/notes: " + "; ".join(errors))
    print("-" * 68)

    if not detections:
        print("FIRMS: CLEAR — no satellite fire hotspots detected in the area. (good news)")
    else:
        flag = ("NEAR HOME"
                if close
                else f"in wider area (none within {close_km:.0f} km of Serra)")
        print(f"FIRMS: {len(detections)} hotspot(s) detected — {flag}.")
        print("Nearest FIRMS detections:")
        for d in detections[:10]:
            print(
                f"  - {d['dist_km']:>5} km {d['dir']:>3} of Serra | "
                f"{d['acq_date']} {d['acq_time_utc']}UTC | {d['sensor']} | "
                f"conf {d['confidence']} | FRP {d['frp_mw']}MW | {d['daynight']} | "
                f"({d['lat']},{d['lon']})"
            )

    print("-" * 68)
    print(
        "Note: hotspots = thermal anomalies — solar farms, industry, agricultural burns can trigger.\n"
        "Cross-check nearest detections against official 112 channels and news before "
        "treating as an active wildfire."
    )
    print("SUMMARY_JSON: " + json.dumps(summary))


if __name__ == "__main__":
    main()
