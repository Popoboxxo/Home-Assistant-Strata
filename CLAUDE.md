# Home-Assistant-Strata

> Projektbeschreibung für Claude-Agenten. Diese Datei ist die **einzige Quelle**
> für projektspezifischen Kontext — Agenten lesen sie, statt eigenen Kontext zu haben.
>
> Generiert von agent-meta v2.0.0-beta.20 — `2026-12-27`
>
> **Längenempfehlung:** 200–500 Zeilen optimal. Über 500 Zeilen → Detailwissen in
> eigene Doku-Dateien (z.B. ARCHITECTURE.md, API.md) auslagern und manuell verlinken.
> Agent-spezifisches Wissen → `.claude/3-project/<rolle>-ext.md` (Extension).
>
> **CLAUDE.md Hierarchie (Claude Code lädt in dieser Reihenfolge):**
> 1. `~/.claude/CLAUDE.md` — global, alle Projekte (~50 Zeilen max, persönliche Präferenzen)
> 2. `<projekt>/CLAUDE.md` — diese Datei, projektspezifisch (von agent-meta verwaltet)
> 3. `<ordner>/CLAUDE.md` — optional in Unterordnern (z.B. `src/backend/CLAUDE.md`)

---

## Eigene Notizen

Hier kannst du eigene, projektspezifische Notizen eintragen. Dieser Bereich wird von `agent-meta` nicht überschrieben!

---

## Projekt

**Name:** Home-Assistant-Strata
**Präfix:** hst
**Plattform:** Home Assistant Custom Integration (HACS)
**Beschreibung:** HACS Custom Integration fuer den lokalen LLM-Server Strata - Assist Conversation Agent, Status-/Hardware-Sensoren und Modell-Lade-/Entlade-Buttons, komplett im LAN.

> Struktur: siehe Verzeichnisstruktur im Repo (`ls`/`find`); deklarativ: `.meta-config/project.yaml` → `variables.PROJECT_STRUCTURE`.

**Verzeichnisstruktur:**
```
custom_components/strata/
  __init__.py        # Setup, StrataCoordinator, runtime_data, PLATFORMS
  api.py             # StrataClient: Bearer-Key, /health, /v1/status, /metrics, chat, load/unload
  config_flow.py     # User/Reauth/Reconfigure/Options Flow, Passwort-Selector
  conversation.py    # ConversationEntity + AbstractConversationAgent, ChatLog, Tool-Loop
  sensor.py          # Status-, Token-, Queue-, GPU-/RAM-Sensoren
  binary_sensor.py   # Modell geladen / busy
  button.py          # Modell laden / entladen
  entity.py          # Basis-Entity (unique_id, device_info)
  const.py
  manifest.json
  strings.json
  translations/en.json, translations/de.json
  brand/icon.png
tests/               # pytest_homeassistant_custom_component (Smoke, Config-Flow, Uebersetzungen)
.github/workflows/validate.yml   # Jobs: Tests & lint, hacs, hassfest

```

> Runtime & Abhängigkeiten: siehe Projekt-Manifest (`pyproject.toml` / `requirements.txt` / `package.json` / `manifest.json`).

**Entry-Point:** `custom_components/strata/__init__.py - async_setup_entry`

**Besondere Patterns:**
- Pro Config-Entry ein StrataClient + DataUpdateCoordinator; unique_id `{entry_id}_{key}` und DeviceInfo ab Entity #1.
- Conversation: ChatLog -> Nachrichten/Tools -> `/v1/chat/completions` -> Tool-Calls ueber `chat_log.async_add_assistant_content`, bis keine tool_results mehr offen sind.
- Config-Flow: User/Reauth/Reconfigure; API-Key als Passwort-TextSelector; leeres Key-Feld im Reconfigure = gespeicherten Key behalten; Duplikat-Schutz host+port mit Selbst-Ausschluss.
- Fehler-Mapping: 401/403 -> ConfigEntryAuthFailed, nicht erreichbar -> ConfigEntryNotReady/UpdateFailed; Buttons werfen HomeAssistantError.
- HACS-Default-Kriterien: HACS-Action ohne Ignores gruen (lokales brand/icon.png), hassfest, vollstaendiges GitHub Release, Topics/Issues/Description/Lizenz, kein Core-Domain-Konflikt.

## Code-Konventionen

- Python 3.13, Home-Assistant-Integrationskonventionen (async, DataUpdateCoordinator, runtime_data).
- snake_case Module/Funktionen, PascalCase Klassen; Type Hints; keine blockierenden Calls im Event-Loop.
- unique_id und device_info ab der ersten Entity; has_entity_name + translation_key; state_class/device_class setzen.
- Keine Secrets in Logs, State-Attributen, Exceptions, Diagnostics oder Git.

## Build & Development

```bash
# Build
(kein Build - reine Python/HACS-Integration)

# Tests
/opt/data/ha-workspace/envs/ha-strata/bin/python -m pytest -q

# Dev-Stack starten
(kein Dev-Stack - Tests gegen HA-Stubs / isoliertes HA-Test-Env; E2E nur QS/Sandbox)

# Nach Änderungen neu laden

```

## Anforderungs-Kategorien

Kategorien für Anforderungen:

- Assist/Conversation Agent und Tool-Calling
- Status-/Hardware-Sensoren und Binary-Sensoren
- Modell-Lifecycle-Buttons (laden/entladen)
- Config Flow, Reauth, Reconfigure, Options
- HACS/CI, Uebersetzungen, Doku


## Commands

commands/0-external/ < commands/1-generic/ < commands/2-platform/ (spätere gewinnt); Kollision überschreibt Projektdatei mit Backup.

## Agenten-Konfiguration

<!-- agent-meta:managed-begin -->
<!-- Dieser Block wird von sync.py bei jedem sync automatisch aktualisiert. -->
<!-- Manuelle Änderungen hier werden überschrieben. -->

> **AI ROUTING:** Claude -> CLAUDE.md | Opencode -> AGENTS.md

Generiert von agent-meta v2.0.0-beta.20 — `2026-12-27`
DoD-Preset: **standard** | REQ-Traceability: false | Tests: true | Codebase-Overview: false | Security-Audit: false
> **Einstiegspunkt:** Starte mit dem `orchestrator`-Agenten für alle Entwicklungsaufgaben — Ausnahmen siehe Abschnitt »Orchestrator — Universal Router«.
<!-- agent-meta:managed-end -->
