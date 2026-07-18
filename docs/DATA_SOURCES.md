# Data sources

## What's the same everywhere in Spain
- **AEMET** (aemet.es) — national meteorological warnings (avisos), standardized verde/amarillo/naranja/rojo, plus heat-wave and dry-storm alerts.
- **NASA FIRMS** (VIIRS + MODIS) and **EU EFFIS** — global satellite hotspot detection. See `../skills/firms-hotspot-check/`.
- **112** — the single emergency number, everywhere in Spain.

## What varies by region
Every comunidad autónoma runs its own forest-fire pre-emergency plan, portal, and level scale. See `REGIONAL_SYSTEMS.md` for what's documented so far, and `../CONFIGURATION.md` for how to research your own.

## Full source list — Serra & Náquera reference implementation (Comunitat Valenciana)
In trust order, as encoded in `../examples/serra-naquera/SYSTEM_PROMPT.md`:

### 1. Official declared level — primary, carries legal force
- **prevencionincendiosgva.es** (Generalitat Valenciana, Servei de Prevenció d'Incendis Forestals)
  - Daily declared level by zone: `https://prevencionincendiosgva.es/Meteorologia/NivelPreemergenciaList` — HTML table, one row per day, columns `Z.1N Z.1S Z.2 Z.3 Z.4 Z.5 Z.6`.
  - Serra & Náquera = **PREVIFOC Zona 2** (Camp de Túria / Valencia prelitoral-north). Zona 3 (interior) is also checked since Serra backs onto it.
  - AEMET danger-detail PDF, predictable by date: `https://prevencionincendiosgva.es/Documents/Uploads/InformesMeteo/{YYYY}/Riesgo_Incendios_{YYYY-MM-DD}_Valencia.pdf`

### 2. Official confirmation & weather context
- **GVA press** (comunica.gva.es, mirrored by Europa Press) — press releases on region-wide Nivel 3 declarations, with exact dates and restriction lists.
- **AEMET** (aemet.es) — meteorological fire-danger index, heat-wave / dry-storm alerts.

### 3. Is anything burning right now?
- **Regional news** — Levante-EMV, Europa Press, València Plaza, Cadena SER — fastest signal for a named incident, evacuation, or road closure.
- **Satellite hotspots** — NASA FIRMS + EFFIS.

### 4. Canonical but unreliable — try briefly, never depend on
- **112cv.gva.es** and the **112cv.com** map app — the "official" 112 face of this data, but it frequently times out or blocks automated access. Never invent or carry over a level if this fails; just say it was unreachable.
- **X/@GVA112, @BombersValencia** — optional colour, usually unreadable without login.
