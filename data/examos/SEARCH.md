# ExamOS – Verbindlicher Such-Workflow für unbekannte Examensfälle

Gilt für ChatGPT, Claude und Muse. Ziel: extrem effizient und nachvollziehbar vergleichbare Fälle finden, statt frei zu raten.
1. **Trefferliste zuerst:** `python3 data/examos/extensions/claude/suche.py --datei sachverhalt.txt --normen "§ 812 BGB"` ausführen. Es durchsucht Volltexte und Normen, auch im privaten Korpus, und nennt Dateipfad und Warnungen. Ohne Python: `data/examos/corpus/INDEX.md` gezielt nach Normen, Titel und Schwerpunkt durchsuchen, nicht vollständig einlesen. Niemals ohne Trefferliste beginnen.
2. **Relevanten Schwerpunkt öffnen:** Nur die passende(n) Datei(en) `data/examos/corpus/<rechtsgebiet>--<schwerpunkt>.md` lesen; bei Unsicherheit maximal die zwei nächstliegenden Schwerpunkte.
3. **normen_loesung abgleichen:** Kandidaten nach `normen_loesung`, Metadaten und Sachverhaltsmerkmalen filtern/ranken; Normübereinstimmung schlägt bloße Titelähnlichkeit.
4. **Grundprinzipien prüfen:** Einschlägige Einträge aus `grundprinzipien` (im selben Schwerpunkt bzw. über INDEX) für Aufbau, Definitionen und Prüfungsschemata heranziehen.
5. **Vergleichbare Musterlösungen Satz für Satz lesen:** Die besten Treffer vollständig lesen; jeden Satz als Obersatz, Definition, Subsumtion, Streitentscheid oder Ergebnis einordnen und Unterschiede zum neuen Sachverhalt notieren. Nichts ungeprüft kopieren.
6. **Eigenes Gutachten ableiten:** Aus Normen, Grundprinzipien und Vergleichsfällen eine eigene, auf den unbekannten Fall zugeschnittene Gliederung und Lösung formulieren; Abweichungen begründen.
7. **Geltendes Recht prüfen:** Jede tragende Bundesnorm im Wortlaut nachschlagen (`suche.py --norm "§ 434 BGB"` oder `extensions/claude/gesetze/`). Meldet die Suche `ACHTUNG`, die Musterlösung nur für Aufbau und Argumente nutzen und die Norm neu subsumieren (`extensions/claude/aenderungen.md`). Landesrecht: `extensions/claude/landesrecht_nrw.md`.
8. **Pflichtkontrolle vor Abgabe:**
   - Vertragliche Ansprüche vor gesetzlichen geprüft, auch wenn sie scheitern?
   - Jede Person, jede Handlung und jedes Tatobjekt erfasst? Bei verfehltem Objekt auch Versuch am gewollten Objekt?
   - Bei Qualifikationen Vollendung und Versuch getrennt geprüft?
   - Hängt das Ergebnis an einem Grenzwert, einer Frist oder einem Streit? Dann Gegenansicht darstellen und entscheiden.
   - Alle Angaben im Sachverhalt verwertet, alle Zusatzfragen beantwortet?
9. **task_key zitieren:** Jede verwendete Vergleichsaufgabe mit `task_key`, Corpus und Datei zitieren; ohne Treffer ausdrücklich sagen, dass der Korpus keinen vergleichbaren Fall enthält.
## Regeln
- Rohdaten in `data/examos/raw/` sind unveränderte BenGER-Originale und werden nie überschrieben; Markdown in `corpus/` ist die les-/durchsuchbare Ableitung.
- Erweiterungen nur nach `extensions/TEMPLATE.md` und nur mit eigenen/lizenzierten Fällen samt Herkunft und Lizenz.
