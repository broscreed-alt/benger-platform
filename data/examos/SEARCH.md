# ExamOS – Verbindlicher Such-Workflow für unbekannte Examensfälle

Gilt für ChatGPT, Claude und Muse. Ziel: extrem effizient und nachvollziehbar vergleichbare Fälle finden, statt frei zu raten.
1. **INDEX zuerst:** `data/examos/corpus/INDEX.md` durchsuchen (Rechtsgebiet, Schwerpunkt, Titel, Stichworte, Normen, `task_key`). Niemals ohne INDEX-Trefferliste beginnen.
2. **Relevanten Schwerpunkt öffnen:** Nur die passende(n) Datei(en) `data/examos/corpus/<rechtsgebiet>--<schwerpunkt>.md` lesen; bei Unsicherheit maximal die zwei nächstliegenden Schwerpunkte.
3. **normen_loesung abgleichen:** Kandidaten nach `normen_loesung`, Metadaten und Sachverhaltsmerkmalen filtern/ranken; Normübereinstimmung schlägt bloße Titelähnlichkeit.
4. **Grundprinzipien prüfen:** Einschlägige Einträge aus `grundprinzipien` (im selben Schwerpunkt bzw. über INDEX) für Aufbau, Definitionen und Prüfungsschemata heranziehen.
5. **Vergleichbare Musterlösungen Satz für Satz lesen:** Die besten Treffer vollständig lesen; jeden Satz als Obersatz, Definition, Subsumtion, Streitentscheid oder Ergebnis einordnen und Unterschiede zum neuen Sachverhalt notieren. Nichts ungeprüft kopieren.
6. **Eigenes Gutachten ableiten:** Aus Normen, Grundprinzipien und Vergleichsfällen eine eigene, auf den unbekannten Fall zugeschnittene Gliederung und Lösung formulieren; Abweichungen begründen.
7. **task_key zitieren:** Jede verwendete Vergleichsaufgabe mit `task_key`, Corpus und Datei zitieren; ohne Treffer ausdrücklich sagen, dass der Korpus keinen vergleichbaren Fall enthält.
## Regeln
- Rohdaten in `data/examos/raw/` sind unveränderte BenGER-Originale und werden nie überschrieben; Markdown in `corpus/` ist die les-/durchsuchbare Ableitung.
- Erweiterungen nur nach `extensions/TEMPLATE.md` und nur mit eigenen/lizenzierten Fällen samt Herkunft und Lizenz.
