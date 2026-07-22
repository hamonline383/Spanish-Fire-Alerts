# Rebuilding this in Hyperagent

1. **Fill in `../CONFIGURATION.md` first.** Work out your location details and — the part that actually takes research — your region's own forest-fire alert system (check `../docs/REGIONAL_SYSTEMS.md` first; Valencia, Andalucía, Catalunya and Galicia are already documented there). Don't skip this: the whole point of this template is that Spain's regions don't share one alert scale.
2. **Create a new agent.** In Hyperagent: sidebar → Agents → New Agent (or ask an existing Hyperagent assistant to build one for you from this repo — see the README shortcut).
3. **Set the system prompt.** Take `SYSTEM_PROMPT.md` and fill in every `{{PLACEHOLDER}}` using what you gathered in step 1. `../examples/serra-naquera/SYSTEM_PROMPT.md` is a fully filled-in reference if you want to see the shape of a finished version.
4. **Enable tools.** Turn on **Web Search** and **Browser** at minimum — the agent needs both to read the official portal and scan news. Optional: **Webpage publishing** if you also want a public status page instead of (or alongside) chat delivery.
5. **Connect a delivery channel.** Telegram, Slack, or email all work — connect whichever you'll use, and set `{{DELIVERY_CHANNEL}}` in the checklist accordingly. If it's Telegram and this is for more than just yourself, authorize the bot in a dedicated group/channel rather than your personal DM.
6. **Add the FIRMS hotspot-check skill.**
   - Create a new skill (e.g. name it "FIRMS Hotspot Check").
   - Paste `../skills/firms-hotspot-check/SKILL.md` in as its documentation.
   - Attach `../skills/firms-hotspot-check/firms_check.py` as its script.
   - Get a **free NASA FIRMS key**: https://firms.modaps.eosdis.nasa.gov/api/map_key/ — enter an email, the key is issued instantly, no cost, no approval wait — and save it as the skill's `FIRMS_MAP_KEY` credential.
   - Set `FIRMS_BBOX` / `FIRMS_HOME` / `FIRMS_CLOSE_KM` for your own area per `../CONFIGURATION.md`.
7. **Turn on Live Mode.** Fill in `LIVE_MODE_CHECKLIST.md`'s placeholders, set the schedule (the reference example runs every 2 hours), and pick your delivery channel. Or start simpler with a single daily 8am schedule and add the adaptive intra-day logic later once you trust the basic briefing.
8. **Test before trusting it.** Open a chat with the new agent and ask for "today's briefing" directly — confirm it can actually reach your region's portal, corroborating source, the FIRMS skill, and news for your area before relying on the schedule.

> **Known issue — live-mode ticks rebound to interactive thread after config changes (v1.1.0)**
>
> If you make an agent configuration change (e.g. via `UpdateAgentConfig`) during an active conversation in the agent's thread, Hyperagent's live-mode scheduler may silently rebind subsequent ticks from a dedicated background thread to your interactive thread. In this state, `ReportAliveStatus` reports success but the automatic alert-push to your delivery channel never fires — briefings are silently dropped. You won't see errors; execution history shows all ticks as `outcome: "success"`.
>
> **Signs you've hit this:** scheduled briefings stop arriving in Telegram/Slack/email after a config session, but manually asking the agent for a briefing still works fine. Checking `GetAgentExecutionHistory` will show a clean `threadId` change at the boundary of the config session.
>
> **Workaround:** add STEP 6 to your live-mode checklist — see `LIVE_MODE_CHECKLIST.md` and `CHANGELOG.md` v1.1.0 for the exact text and rationale. Report the issue to Hyperagent Support with the `threadId` boundary evidence; they can confirm the cause and re-pin the schedule.

No code required beyond the one Python script, which needs nothing beyond the standard library.
