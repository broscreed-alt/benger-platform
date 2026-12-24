# Agent notes for benger-platform

## UI styling

Every frontend change keeps the app's existing look; new features and fixes must not bring their own styling.

- Build UI from the shared components in `services/frontend/src/components/shared/` and keep their look: pill-shaped inputs and select triggers (`Input`, `Textarea`, `Select`), `Collapsible` for anything that opens and closes, `Button`, `Card`, `Tabs`, `Badge`, `Alert`.
- No ad-hoc borders, radii, colours or spacing on top of them, and no bordered boxes around form fields or collapsible sections (repeated items that group several fields use the shared ItemGroup).
- When a piece is missing, add it to the shared components (with a test) and use it there, instead of a local copy.
- Before finishing, compare the change with neighbouring original screens in light and dark mode.

The rules, the component list and the lint guard are in [docs/development/ui-style.md](docs/development/ui-style.md).

# ExamOS / BenGER – AI Collaboration

This fork is the shared workspace for Muse, ChatGPT/Codex and Claude.

## Source of truth
- Upstream: https://github.com/SebastianNagl/benger-platform
- Fork: https://github.com/broscreed-alt/benger-platform
- Runtime: Lightning Studio scratch-studio-devbox, free CPU only. Never enable GPU or paid services without Ma's explicit approval.
- GitHub stores code/docs; Lightning runs Docker, DB, API, frontend and tests.

## Rules for all AIs
- Read README.md and docs/ before changing code.
- Work on feature branches, never force-push main. Small, reviewable commits.
- Never commit .env, API keys, tokens, passwords, personal data or exam solutions that must stay hidden.
- External LLM/email/cloud API keys stay empty unless Ma explicitly approves cost and provider.
- Run relevant tests and report exact commands, exit codes and failures. Never invent results.
- Keep upstream attribution and licences: code Apache-2.0, data CC BY 4.0 where stated.
- Document ExamOS decisions in docs/examos/ with date, decision, reason, open points.

## Local start
Copy services/api/.env.example, services/workers/.env.example and services/frontend/.env.example to .env, fill only local secrets, then:
docker compose -f infra/docker-compose.yml -f infra/docker-compose.dev.yml up --build
Frontend http://localhost:3000, API http://localhost:8000, docs http://localhost:8000/docs

## ExamOS
Für unbekannte Examensfälle ist der Korpus-Workflow in `data/examos/SEARCH.md` verbindlich: zuerst `data/examos/corpus/INDEX.md` durchsuchen, dann relevanten Schwerpunkt öffnen, `normen_loesung` abgleichen, Grundprinzipien prüfen, vergleichbare Musterlösungen Satz für Satz lesen, eigenes Gutachten ableiten und jeden verwendeten Fall mit `task_key` zitieren. Rohdaten in `data/examos/raw/` sind unveränderte BenGER-Originale und dürfen nie überschrieben werden. Erweiterungen nur original/lizenziert nach `data/examos/extensions/TEMPLATE.md` mit Herkunft, Lizenz, Sachverhalt, Musterlösung und Metadaten.
