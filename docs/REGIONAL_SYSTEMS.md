# Regional fire-alert systems in Spain (starting point, not exhaustive)

Spain has no single national forest-fire alert scale. Civil protection is organized by comunidad autónoma, and each region runs its own plan, its own level scale, and its own portal. Two things ARE consistent nationwide and don't need to be reconfigured per region:
- **AEMET** meteorological warnings (avisos) — a standardized verde/amarillo/naranja/rojo color scale used across all of Spain for heat, wind, storms, etc. (aemet.es).
- **112** — the single emergency number everywhere in Spain.

Everything else — the forest-fire-specific plan, its level scale, and what each level actually restricts — is regional. Below is what this project has confirmed so far. If your region isn't listed, see `../CONFIGURATION.md` for how to research and fill it in — and consider sending a pull request once you have it.

## Comunitat Valenciana — PREVIFOC
- **Portal:** prevencionincendiosgva.es (Servei de Prevenció d'Incendis Forestals, Generalitat Valenciana)
- **Scale:** Nivel 1 (verde-amarillo, baja-media) / Nivel 2 (naranja, alta) / Nivel 3 (rojo, extrema) — declared daily, per zone (Z.1N, Z.1S, Z.2 … Z.6).
- **Nivel 3 triggers:** forest-land fire ban (agricultural + recreational) within a 500m influence zone, suspension of forest works, and closure of natural parks.
- **Reference implementation:** `../examples/serra-naquera/` (Serra & Náquera = Zona 2).

## Andalucía — Plan INFOCA
- **Portal/plan:** Plan de Emergencia por Incendios Forestales de Andalucía (Junta de Andalucía).
- **Scale:** three **niveles de preemergencia** tied to an índice de peligrosidad — Preemergencia 1 (moderada), 2 (alta), 3 (extrema) — declared within broader "épocas de peligro" (bajo/medio/alto, roughly May–October for the high season).
- **Structurally close to** the Valencia 1/2/3 scheme, but it's a different plan/portal with its own declarations — don't assume the numbers are comparable day-to-day.
- Sources: [Plan de emergencia PDF](https://www.aamaa.es/documentosnodescarga/plandeemergenciaincendiosforestalesandalucia.pdf), [Junta de Andalucía Plan INFOCA portal](https://www.juntadeandalucia.es/medioambiente/portal/areas-tematicas/medio-forestal/incendios-forestales), [2026 preemergencia activation coverage](https://www.elpespunte.es/articulo/andalucia/activan-fase-preemergencia-plan-infoca-riesgo-incendios-forestales/20260522090119134968.html).

## Catalunya — Pla Alfa (+ Pla INFOCAT)
- **Portal/plan:** Pla Alfa (Cos d'Agents Rurals, Departament d'Interior) sets a **daily, municipality-level** danger score; sustained high danger can trigger **Pla INFOCAT** (Protecció Civil) emergency phases.
- **Scale:** 5 levels, 0–4 — 0 (baix), 1 (moderat — restrictions start within 500m of forest land), 2 (vigilància exclusiva), 3 (totes les activitats de risc autoritzades queden suspeses), 4 (extrem — accés restringit als massissos forestals). Level 3+ can trigger INFOCAT's prealerta phase; level 4 can trigger its alerta phase.
- **Different shape from Valencia/Andalucía** — 5 levels instead of 3, and it's explicitly two layered plans (daily Alfa level vs. INFOCAT emergency phase), not one number.
- Sources: [Agents Rurals — Pla Alfa](https://interior.gencat.cat/ca/arees_dactuacio/agents-rurals/pla-alfa/index.html), [explainer via Consell Comarcal de la Garrotxa](https://www.garrotxa.cat/2026/07/08/que-significa-un-nivell-en-el-pla-alfa/), [2026 Nivell 4 activation coverage](https://www.cronicaglobal.cat/vida/20260622/activat-municipis-catalans-nivell-pla-alfa-dincendi/1003742773357_0.html).

## Galicia — PLADIGA / PEIFOGA, via the IRDI index
- **Portal/plan:** PLADIGA (Plan de Prevención y Defensa contra los Incendios Forestales de Galicia), backstopped by PEIFOGA for the most severe incidents.
- **Scale:** two separate axes —
  1. A **daily forecast risk index (IRDI)**, based on the Canadian Fire Weather Index: bajo / moderado / alto / muy alto / extremo.
  2. A per-incident **"Situación 0/1/2"** operational level, assigned once a fire is actually burning, based on its potential severity — this is not a forecast, it's a live-incident escalation level.
- Citizen tools: free hotline **085** to report fires, anonymous arson tip line **900 815 085**, live large-fire updates via `@incendios085`.
- Sources: [Consellería do Medio Rural — PLADIGA 2026](https://mediorural.xunta.gal/es/temas/defensa-monte/pladiga-2026), [IRDI index](https://mediorural.xunta.gal/es/temas/defensa-monte/irdi).

## Everywhere else
Not yet researched here. To fill in your own region:
1. Search "[tu comunidad autónoma] plan incendios forestales nivel de preemergencia" (or "pla d'incendis", "plan de incendios forestais", depending on regional language).
2. Look for the regional Consejería/Conselleria/Departament responsible for medio ambiente, medio rural, or interior/emergencias — that's usually who publishes the daily or seasonal level.
3. Note: level scale, what triggers each level, and what each level actually restricts (burning bans, access bans, machinery restrictions) — these are the pieces `agent/SYSTEM_PROMPT.md` needs filled in.
4. Add what you find back here (see `CONFIGURATION.md`) so the next person doesn't start from zero.

*This table reflects what was verified via web search in July 2026 — regional plans get revised; always confirm against the current official source rather than trusting this table blindly, exactly the way the underlying agent is designed to distrust stale data.*
