# Agent notes for benger-platform

## UI styling

Every frontend change keeps the app's existing look; new features and fixes must not bring their own styling.

- Build UI from the shared components in `services/frontend/src/components/shared/` and keep their look: pill-shaped inputs and select triggers (`Input`, `Textarea`, `Select`), `Collapsible` for anything that opens and closes, `Button`, `Card`, `Tabs`, `Badge`, `Alert`.
- No ad-hoc borders, radii, colours or spacing on top of them, and no bordered boxes around form fields or collapsible sections (repeated items that group several fields use the shared ItemGroup).
- When a piece is missing, add it to the shared components (with a test) and use it there, instead of a local copy.
- Before finishing, compare the change with neighbouring original screens in light and dark mode.

The rules, the component list and the lint guard are in [docs/development/ui-style.md](docs/development/ui-style.md).

## ExamOS
Für unbekannte Examensfälle ist der Korpus-Workflow in `data/examos/SEARCH.md` verbindlich: zuerst `data/examos/corpus/INDEX.md` durchsuchen, dann relevanten Schwerpunkt öffnen, `normen_loesung` abgleichen, Grundprinzipien prüfen, vergleichbare Musterlösungen Satz für Satz lesen, eigenes Gutachten ableiten und jeden verwendeten Fall mit `task_key` zitieren. Rohdaten in `data/examos/raw/` sind unveränderte BenGER-Originale und dürfen nie überschrieben werden. Erweiterungen nur original/lizenziert nach `data/examos/extensions/TEMPLATE.md` mit Herkunft, Lizenz, Sachverhalt, Musterlösung und Metadaten.
