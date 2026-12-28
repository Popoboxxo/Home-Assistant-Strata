# Routing-Details

Vollständige Routing-Regeln. Nur bei Bedarf lesen — der Always-on-Block im Orchestrator enthält die kompakte Zeilenform.

## accessibility-specialist

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | accessibility, a11y, WCAG, ARIA, screen reader, keyboard navigation, color contrast, focus management |
| examples | Audite die Komponente auf WCAG-Konformität. |
| output_contract | a11y-audit-v1 |
| input_contracts | component-build-v1 |

## agent-meta-manager

| Feld | Wert |
|------|------|
| intents | meta |
| size_class | M |
| priority | — |
| keywords | Meta-Fragen, agent-meta, Agenten verwalten |
| examples | Upgrade agent-meta im Projekt und sync neu. |
| output_contract | — |
| input_contracts | config-patch-proposal-v1, doctor-findings-v1 |

## agent-meta-scout

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Scout, neue Skills, Ökosystem |
| examples | Scoute neue Skills und Rollen für Claude Code. |
| output_contract | — |
| input_contracts | — |

## ai-governance-engineer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Modellrisiko, Model Card, EU AI Act, NIST AI RMF, Risikoklassifikation KI, Bias-Bewertung, Decision Record, KI-Governance |
| examples | Klassifiziere das Modellrisiko unseres Bewertungs-Agenten und erstelle die Model Card.; Mappe das KI-System auf EU AI Act und NIST AI RMF und benenne das Restrisiko mit Owner. |
| output_contract | ai-governance-assessment-v1 |
| input_contracts | task-spec-v1, eval-result-v1 |

## ai-observability-engineer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Task Success Rate, Reasoning Quality, Approval Request Rate, Agenten-Telemetrie, Token-Kosten pro Task, Drift-Erkennung, Agenten-Observability |
| examples | Der Agent läuft, macht aber die falschen Entscheidungen — welche SLI zeigt das?; Baue Reasoning-Quality-Sampling über 5–10 % der Agenten-Operationen und alarmiere auf die Leading Indicators. |
| output_contract | agent-observability-v1 |
| input_contracts | task-spec-v1, eval-result-v1 |

## ai-security-guardian

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | AI code security, vibe coding security, halluzinierte Dependencies, fake packages, fabricated IAM, insecure defaults, brittle logic, phantom endpoints |
| examples | Prüfe den KI-Code auf halluzinierte Dependencies. |
| output_contract | ai-security-audit-v1 |
| input_contracts | — |

## api-specialist

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | API, OpenAPI, Contract-First |
| examples | Entwirf die OpenAPI-Spec für den Endpoint. |
| output_contract | api-spec-v1 |
| input_contracts | — |

## app-lifecycle-governor

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | App Ownership, orphan app, Lifecycle Management, Deprecation Plan, SLA Validation, Data Classification, App Inventory |
| examples | Prüfe Ownership und Deprecation-Plan der App. |
| output_contract | lifecycle-audit-v1 |
| input_contracts | — |

## backend-reviewer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Backend Review, API prüfen, Silent Failures |
| examples | Reviewe die API auf Silent Failures. |
| output_contract | — |
| input_contracts | — |

## bug-feature-analyzer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Triage, Bug/Feature, klassifizieren |
| examples | Triagiere die neue Issue-Meldung. |
| output_contract | — |
| input_contracts | — |

## code-reviewer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Code Review, Code-Qualität, Audit |
| examples | Reviewe den Merge-Request auf Code-Qualität. |
| output_contract | review-output-v1 |
| input_contracts | dev-result-v1, component-build-v1 |

## concept-architect

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Systemdesign, Systemarchitektur, Komponenten-Design, Trade-off |
| examples | Entwirf das Systemdesign für die komplexe Änderung.; Analysiere die Trade-offs für die Komponenten-Grenzen. |
| output_contract | concept-arch-output-v1 |
| input_contracts | ideation-output-v1, explorer-output-v1, concept-review-v1, task-spec-v1 |

## concept-reviewer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Konzept Review, Design Review |
| examples | Reviewe das Konzept auf Vollständigkeit und Risiken. |
| output_contract | concept-review-v1 |
| input_contracts | ideation-output-v1, concept-spec-v1, concept-arch-output-v1 |

## concept-specifier

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Spezifikation, Konzept-Spezifikation, Interface-Contracts |
| examples | Schreibe die technische Spezifikation aus dem Konzept.; Spezifiziere Interface-Contracts und Akzeptanzkriterien für die Änderung. |
| output_contract | concept-spec-v1 |
| input_contracts | ideation-output-v1, explorer-output-v1, concept-review-v1, task-spec-v1 |

## control-framework-assessor

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Kontrollrahmen pruefen, COSO, COBIT, ITGC, Kontrollaktivitaeten bewerten, Wirksamkeit der Kontrollen, Kontrollumfeld, Pruefungsfeststellung, Restrisiko bewerten, Three Lines |
| examples | Bewerte unsere Governance- und Kontrollprozesse gegen das COSO-Rahmenwerk und liefere belegte Feststellungen.; Pruefe die IT general controls des Deployment-Pfads und bewerte das Restrisiko je Feststellung.; Verifiziere im Follow-up, ob die vereinbarten Korrekturmassnahmen tatsaechlich wirksam sind. |
| output_contract | control-assessment-v1 |
| input_contracts | audit-plan-v1, lifecycle-audit-v1, dependency-audit-v1, ai-security-audit-v1, slo-report-v1, log-analysis-v1, review-output-v1, rca-report-v1 |

## copyeditor

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Lektorat, Stil verbessern, Satzbau, Wortwiederholungen, roter Faden, copyediting |
| examples | Verbessere Stil und Satzbau des Texts. |
| output_contract | — |
| input_contracts | — |

## data-engineer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | ETL, ELT, data pipeline, data quality, lineage, streaming, batch, schema registry |
| examples | Baue die ETL-Pipeline. |
| output_contract | data-pipeline-v1 |
| input_contracts | rag-pipeline-v1 |

## database-engineer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | database, schema, migration, query optimization, index, SQL, db-design |
| examples | Entwirf das Schema für die Migration. |
| output_contract | db-schema-v1 |
| input_contracts | req-output-v1, api-spec-v1 |

## database-reviewer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Datenbank Review, Migration prüfen, SQL Review |
| examples | Reviewe die Migration auf N+1 und Injection-Risiken. |
| output_contract | — |
| input_contracts | — |

## dependency-auditor

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | dependency, license, SBOM, package audit, vulnerability, outdated, supply chain |
| examples | Prüfe die Dependencies auf veraltete und verwundbare Pakete. |
| output_contract | dependency-audit-v1 |
| input_contracts | — |

## design-system-architect

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Design-System, Design-Token, Design-Tokens, Farbschema, Variant-Contract |
| examples | Übersetze das Design-System-Schema in Token-Artefakte. |
| output_contract | design-token-contract-v1 |
| input_contracts | design-spec-v1 |

## developer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Bugfix, Implementierung, Code schreiben, small refactor |
| examples | Implementiere das Feature X.; Fixe den Bug in cache.py. |
| output_contract | dev-result-v1 |
| input_contracts | task-spec-v1, review-output-v1, e2e-result-v1, db-schema-v1, rca-report-v1, slo-report-v1, data-pipeline-v1, a11y-audit-v1, refactoring-plan-v1, design-spec-v1, api-spec-v1, explorer-output-v1, concept-spec-v1, eval-result-v1, rag-pipeline-v1, agent-observability-v1, prompt-spec-v1 |

## devops-engineer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | CI/CD, Kubernetes, Infrastruktur |
| examples | Richte die CI/CD-Pipeline ein. |
| output_contract | — |
| input_contracts | — |

## docker

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Docker, Dev-Stack, Container |
| examples | Starte den Dev-Stack. |
| output_contract | — |
| input_contracts | — |

## documenter

| Feld | Wert |
|------|------|
| intents | docs |
| size_class | M |
| priority | — |
| keywords | Dokumentation, README, Docs, Doku |
| examples | Aktualisiere README und CODEBASE_OVERVIEW. |
| output_contract | — |
| input_contracts | slo-report-v1, refactoring-plan-v1 |

## e2e-tester

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | E2E, End-to-End, Browser-Test, visuelle Regression, browser accessibility, browser a11y check |
| examples | Führe einen E2E-Browser-Test für den Login-Flow aus. |
| output_contract | e2e-result-v1 |
| input_contracts | task-spec-v1, dev-result-v1 |

## effort-estimator

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Aufwand, Schätzung, Kosten |
| examples | Schätze den Aufwand für dieses Feature. |
| output_contract | — |
| input_contracts | — |

## explorer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Codebase, Dependencies, Impact, Recherche |
| examples | Recherchiere die Codebase-Abhängigkeiten (read-only). |
| output_contract | explorer-output-v1 |
| input_contracts | task-spec-v1 |

## export-manager

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Export, Routing, Target |
| examples | Exportiere den Bericht nach Confluence. |
| output_contract | — |
| input_contracts | — |

## feedback

| Feld | Wert |
|------|------|
| intents | meta, triage |
| size_class | S |
| priority | — |
| keywords | Feedback, Issue, Bug melden |
| examples | Melde diesen Bug als GitHub-Issue. |
| output_contract | — |
| input_contracts | dependency-audit-v1, prompt-governance-v1, lifecycle-audit-v1, ai-governance-assessment-v1, fraud-risk-assessment-v1, control-assessment-v1 |

## fraud-risk-assessor

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Betrugsrisiko bewerten, fraud risk assessment, Betrugsdreieck, Fraud Triangle, Red Flags bewerten, Anti-Fraud-Programm, Hinweisgeber-Hotline, Betrugspraevention, occupational fraud, Fraud Hexagon |
| examples | Bewerte das Betrugsrisiko unserer Zahlungsprozesse inklusive Szenarien und Red Flags.; Pruefe, ob unser Anti-Fraud-Programm ueber Abschreckung, Praevention, Aufdeckung und Untersuchung tragfaehig ist.; Bewerte die Wirksamkeit unserer Hinweisgeber-Hotline und der Meldeprozesse. |
| output_contract | fraud-risk-assessment-v1 |
| input_contracts | lifecycle-audit-v1, dependency-audit-v1, ai-security-audit-v1, log-analysis-v1, rca-report-v1 |

## frontend-component-engineer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | UI-Komponente, React-Komponente, Frontend-Komponente, Komponente bauen |
| examples | Baue die React-Komponente nach der Screen-Spec. |
| output_contract | component-build-v1 |
| input_contracts | design-token-contract-v1, design-spec-v1 |

## frontend-reviewer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Frontend Review, Komponenten prüfen, React/Vue prüfen |
| examples | Reviewe die Frontend-Komponenten auf SSR-Probleme. |
| output_contract | — |
| input_contracts | — |

## git

| Feld | Wert |
|------|------|
| intents | git |
| size_class | S |
| priority | — |
| keywords | Git, Commit, Branch, Push, Pull |
| examples | Committe die Änderungen auf einem Feature-Branch.; Push den Branch und erstelle den PR. |
| output_contract | — |
| input_contracts | — |

## ideation

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Idee, Konzept, product vision, product idea |
| examples | Erkunde Ideen für das Plugin-System. |
| output_contract | ideation-output-v1 |
| input_contracts | — |

## incident-responder

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | incident, outage, RCA, root cause, post-mortem, hotfix, P0, P1 |
| examples | P0-Incident: Produktion down — koordiniere das RCA. |
| output_contract | rca-report-v1 |
| input_contracts | log-analysis-v1 |

## llm-evaluator

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | LLM Evaluation, Eval-Suite, Golden Dataset, LLM-as-judge, Rubrik, Regressions-Gate, Prompt-Änderung bewerten |
| examples | Miss die Antwortqualität dieser Prompt-Änderung gegen unser Golden Dataset.; Baue eine Eval-Suite mit Rubriken und prüfe, ob der Prompt-Wechsel eine Regression bringt. |
| output_contract | eval-result-v1 |
| input_contracts | task-spec-v1, rag-pipeline-v1, ai-governance-assessment-v1, dev-result-v1 |

## log-analyzer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Log, Logs, Fehleranalyse |
| examples | Analysiere die Fehler-Logs der letzten Session. |
| output_contract | log-analysis-v1 |
| input_contracts | — |

## mammouth-expert

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Mammouth, Mammouth Code |
| examples | Wie nutze ich die Mammouth-Plan/Build-Modes? |
| output_contract | — |
| input_contracts | — |

## meta-feedback

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Meta-Feedback, Verbesserung |
| examples | Reiche den Verbesserungsvorschlag als Issue ein. |
| output_contract | — |
| input_contracts | — |

## openscad-developer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | OpenSCAD, 3D-Modell, CAD-Modell, parametrisches Modell, STL-Export |
| examples | Erstelle ein parametrisches OpenSCAD-Modell für ein Zahnrad.; Optimiere das Gehäuse für den 3D-Druck und exportiere es als STL. |
| output_contract | — |
| input_contracts | — |

## performance-optimizer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Performance, Bottleneck, Optimierung |
| examples | Optimiere die Performance der langsamen Query. |
| output_contract | — |
| input_contracts | — |

## planner

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Plan, Planung, Schritte, Umsetzungsplan, wie setzen wir das um, plane, Plan erstellen, Umsetzungsplan erstellen, Implementierungsplan |
| examples | Plane die Umsetzung in konkrete Schritte.; Erstelle den Umsetzungsplan für das Feature. |
| output_contract | — |
| input_contracts | — |

## product-manager

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | backlog, user story, sprint planning, prioritization, RICE, MoSCoW, roadmap, KPI |
| examples | Priorisiere das Backlog für den Sprint. |
| output_contract | backlog-v1 |
| input_contracts | — |

## prompt-engineer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Prompt, Prompt Engineering, Agenten-Definition |
| examples | Optimiere die Agenten-Definition für weniger Token. |
| output_contract | prompt-spec-v1 |
| input_contracts | task-spec-v1, eval-result-v1 |

## prompt-governor

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Prompt Governance, Prompt Audit, PromptBOM, Prompt Provenance, banned prompt pattern, Prompt Safety |
| examples | Prüfe die Prompts auf verbotene Unsafe-Patterns. |
| output_contract | prompt-governance-v1 |
| input_contracts | — |

## proofreader

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Korrektorat, Rechtschreibung, Grammatik prüfen, Zeichensetzung, proofreading, Tippfehler |
| examples | Korrigiere Rechtschreibung und Grammatik. |
| output_contract | — |
| input_contracts | — |

## rag-engineer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | RAG, Retrieval, Chunking, Embedding, Vektordatenbank, Reranking, Hybrid Search, recall@k |
| examples | Unser RAG findet die relevanten Dokumente nicht — wo liegt der Verlust?; Wähle die Chunking-Strategie und miss recall@k auf unserem Retrieval-Eval-Set. |
| output_contract | rag-pipeline-v1 |
| input_contracts | task-spec-v1, eval-result-v1 |

## refactoring-specialist

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | refactoring, strangler fig, legacy modernization, code smell, systematic transformation, framework upgrade |
| examples | Modernisiere das Legacy-Modul mit Strangler-Fig. |
| output_contract | refactoring-plan-v1 |
| input_contracts | task-spec-v1, explorer-output-v1 |

## release

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Release, Version, Changelog |
| examples | Erstelle den Release mit Changelog. |
| output_contract | — |
| input_contracts | — |

## requirements

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Anforderungen, REQ-ID, Requirements |
| examples | Nimm diese Anforderung auf und vergib eine REQ-ID. |
| output_contract | req-output-v1 |
| input_contracts | ideation-output-v1, task-spec-v1, backlog-v1 |

## risk-based-audit-planner

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | risikobasierte Pruefungsplanung, Pruefungsuniversum, audit universe, Auditable Area, Pruefungsumfang festlegen, Kontrollmatrix, Pruefungsprogramm erstellen, Fraud-Brainstorming, Inhaerentes und Restrisiko, risikobasierter Pruefungsplan |
| examples | Plane eine risikobasierte Pruefung unseres Release-Prozesses und lege Umfang, Timing und Ressourcen fest.; Baue aus dem Pruefungsuniversum die Kandidaten fuer dieses Quartal und begruende die Priorisierung.; Erstelle die Risiko-Kontroll-Matrix fuer den Deployment-Pfad inklusive Betrugs-Brainstorming. |
| output_contract | audit-plan-v1 |
| input_contracts | lifecycle-audit-v1, dependency-audit-v1, ai-security-audit-v1, slo-report-v1, log-analysis-v1, rca-report-v1, explorer-output-v1 |

## security-auditor

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Security, Audit, OWASP |
| examples | Prüfe das Projekt auf OWASP-Schwachstellen und Secrets. |
| output_contract | — |
| input_contracts | — |

## sre-engineer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | SLO, SLI, error budget, reliability, runbook, capacity planning, toil, post-mortem |
| examples | Definiere SLIs und SLOs für den Service. |
| output_contract | slo-report-v1 |
| input_contracts | agent-observability-v1, eval-result-v1 |

## technical-writer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | API reference, getting started, tutorial, SDK docs, release notes, quickstart, user guide, microcopy |
| examples | Schreibe die Getting-Started-Doku. |
| output_contract | external-doc-v1 |
| input_contracts | — |

## test-executor

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Tests ausführen, Test-Suite, Re-Run, Fix-Verify, CI-Verify |
| examples | Führe die bestehende Test-Suite aus und melde die Counts. |
| output_contract | test-execution-report-v1 |
| input_contracts | task-spec-v1, dev-result-v1 |

## tester

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | Tests, TDD, Testabdeckung |
| examples | Schreibe Tests für das Modul (TDD).; Sichere die Testabdeckung für dieses Modul. |
| output_contract | test-result-v1 |
| input_contracts | task-spec-v1, req-output-v1, component-build-v1 |

## ui-reviewer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | UI Review, Design-Token prüfen, UI-Konsistenz |
| examples | Reviewe das UI auf Design-Token-Konformität. |
| output_contract | — |
| input_contracts | — |

## ui-ux-designer

| Feld | Wert |
|------|------|
| intents | — |
| size_class | M |
| priority | — |
| keywords | UI, UX, Mockup, Design |
| examples | Erstelle das UI-Mockup für den Screen. |
| output_contract | design-spec-v1 |
| input_contracts | — |
