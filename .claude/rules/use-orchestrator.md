# CRITICAL GATE
MAIN CHAT darf nicht selbst editieren. ALLES -> `orchestrator`. Keine Ausnahmen.

## Git Delegation
Git-Mutationen -> `git` Agent. Strict: Main Chat ohne Bash (auch read-only Git) — Lesezugriffe via Subagent.
**Merge-Muster (#1172):** Main Chat -> `git` direkt (PR-Merges); Orchestrator-Pfad 2026-11-06 als „Merge Without Review" blockiert (Ursache außerhalb des Repos, nicht reproduziert), Fallback; #783.
Ohne `git`-Sentinel: kein `git init`/`git config`-Write/`git stash` (Guard-Mutationsliste).

**Direct-Dispatch-Ausnahmen:** `orchestrator` ist einziger Dispatcher für Dev/Review/Commit-Loops; Main Chat: Brief. **1-Step** = ein lesender Tool-Call (`Read`/`Glob`/`Grep`), kein Edit/Shell/Spawn. **Ziele:** `orchestrator` (Pflichtroute), `git` (Merge-Muster oder Einzelbefehl). **User-Override** nur `advisory`/`main-chat`, nie `strict`. Verboten: direkter Dispatch an Worker-Rollen (Dev-Tiers, Reviewer, Test-Rollen) statt an `orchestrator`/`git`.

**Geparkter Orchestrator:** Ein Orchestrator mit laufenden Workern ist geparkt, nicht fertig. Keinen zweiten starten; den bestehenden über das verfügbare Worker-Control-/Messaging-Tool fortsetzen (kein neuer Dispatch).

Native Extensions erlaubt; Branch-Guard/DoD binden.
Skill-Loops wie `subagent-driven-development` sind KEINE dritte Ausnahme: nur im `orchestrator`-Loop, nie als Dev-Task-Einstieg. Einzige Ausnahmen: Direct-Dispatch-Ausnahmen (oben).

Anti-Recursion: Worker dürfen nicht an `orchestrator` zurück delegieren.
