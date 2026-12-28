# Home Assistant Strata — Projektkontext für Hermes / Agenten

Experimenteller **Fork** von Daniel (`Popoboxxo`) der HACS-Integration
[tiandeklerk/Home-Assistant-Strata](https://github.com/tiandeklerk/Home-Assistant-Strata)
für den lokalen LLM-Server [Strata](https://github.com/Niko1221/Strata). Ziel: eigene
Erweiterungen ausprobieren; allgemein nützliche Änderungen sollen als PR an den Upstream
zurückfließen (Rückintegration ausdrücklich gewünscht).

- Fork (eigenes Repo): `origin` = `https://github.com/Popoboxxo/Home-Assistant-Strata`
- Upstream (Original-Autor): `upstream` = `https://github.com/tiandeklerk/Home-Assistant-Strata` (read-only)
- Domain `strata` · HACS-Kategorie Integration · aktuelle Fork-Version: **v0.2.0** (Release im Fork)

## Harte Regeln

1. **Nie direkt auf `main` committen/pushen.** Feature-Branch + PR, auch für kleine Fixes.
   Git-Identität im Repo: Daniel Duchrow <Popoboxxo@users.noreply.github.com>.
2. **Keine Secrets** in Logs, Commits, Issues, Diagnostics oder Remote-URLs. API-Keys nur in
   `~/.hermes/.env` (`STRATA_*`) oder im HA-Config-Entry; Tokens nie ausgeben.
3. **Keine Rollbacks** — bei Fehlern forward-fixen. Keine Löschungen ohne Freigabe.
4. **E2E/Tests nur QS/Sandbox**, nie PROD. Am Live-Strata-Server nur lesende Abfragen
   (`/health`, `/v1/status`, `/metrics`); keine Lade-/Entlade-Aktionen ohne ausdrückliche Ansage.
5. Vor dem Push müssen `ruff check`, `ruff format --check` und `pytest` grün sein (CI-Gate).

## Befehle

Eigenes Test-Env (isoliert, **nicht** der Zentral-Venv — der homeassistant-Stack ist groß):

```bash
cd /opt/data/ha-workspace/repos/Home-Assistant-Strata
PY=/opt/data/ha-workspace/envs/ha-strata/bin/python
$PY -m ruff check custom_components tests
$PY -m ruff format --check custom_components tests
$PY -m pytest -q
```

Test-Stack: `requirements-dev.txt` (gepinnt `pytest-homeassistant-custom-component`, dazu die
`conversation`-Pins `hassil` / `home-assistant-intents` aus dem installierten
`homeassistant/components/conversation/manifest.json`). Nachziehen:
`uv pip install --python /opt/data/ha-workspace/envs/ha-strata/bin/python -r requirements-dev.txt`.

## Architektur / Layout

`custom_components/strata/`: `__init__.py` (Coordinator, Setup, Runtime-Daten), `api.py`
(`StrataClient`: Bearer-Key, `/health`, `/v1/status`, `/metrics`, `/v1/chat/completions`,
`load`/`unload`), `config_flow.py` (User/Reauth/**Reconfigure**/Options), `conversation.py`
(Assist-Agent, ChatLog, Tool-Calls), `sensor.py`, `binary_sensor.py`, `button.py`, `entity.py`,
`const.py`, `strings.json`, `translations/{en,de}.json`, `brand/icon.png`. Tests in `tests/`
(`pytest_homeassistant_custom_component`). CI: `.github/workflows/validate.yml` — Jobs
**Tests & lint**, **hacs**, **hassfest**.

Erprobte Fallstricke:

- Reconfigure: `async_step_reconfigure` definieren; HA erkennt Unterstützung automatisch
  (`hasattr(handler, "async_step_reconfigure")`), `_get_reconfigure_entry()`. Leeres
  API-Key-Feld = gespeicherten Key behalten; Duplikat-Prüfung schließt den eigenen Entry aus;
  `async_update_reload_and_abort(..., reason="reconfigure_successful")` plus Abbruch-String in
  `strings.json`/`translations`.
- Passwort-Felder: `TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))`.
- hassfest: Manifest-Keys in der Reihenfolge `domain`, `name`, dann alphabetisch.
- HACS-Default-Store-Kriterien: HACS-Action **ohne Ignores** grün (dafür lokales
  `brand/icon.png`), hassfest, vollständiges GitHub Release (Tag **und** Release-Notiz),
  Topics/Issues/Description/Lizenz, kein Core-Domain-Konflikt. Offen für den echten
  Default-Eintrag: PR an `hacs/default` (Owner-/Upstream-Frage) — extern, nicht autonom.

## Live-Strata-Server (Daniels LAN)

Mehrere Slots auf Ports 8080–8085, **es läuft immer nur einer** (zuletzt `:8083`, NemoChonk /
RX 9070 XT). Aktiven Port und Zugangsdaten nicht hier hartkodieren — sie stehen in
`~/.hermes/.env` (`STRATA_*`) und im Skill `strata-local-model`. Beim HA-Setup den aktuell
aktiven Port eintragen; über den Reconfigure-Flow änderbar. Verifizierte API-Feldpfade:
`/v1/status` (`model`, `loaded`, `engine`, `activity`, `last_timings`, `machine.gpu/ram`,
`context`), `/metrics` (`live.state` = `idle/reading/generating`, `queued`, `tok_s`).

## Workspace-Kontext

Teil des HA-Integrations-Workspaces `/opt/data/ha-workspace/` (`WORKSPACE.md`, `README.md`,
`.hermes.md`, `scripts/`, `envs/`). Generisches Wissen: Skills `hacs-integration-development`,
`ha-integration-workspace`, `strata-local-model`. Fork-Experiment — Rückintegration an
`tiandeklerk` ist gewünscht, aber ein separater, freizugebender Schritt.
