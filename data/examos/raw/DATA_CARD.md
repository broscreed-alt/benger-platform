# Data card: BenGER task metadata (version 0.2.0)

One row per task for the three BenGER corpora: Benchathon (15), ZJS (581), Grundprinzipien (531). Files: `data/processed/task_metadata.jsonl` (lists kept) and `task_metadata.csv` (lists joined with `|`). Join to scores and to the dataset on `corpus` + `task_key` (ZJS: Fundstelle; Benchathon: `benchathon_NN`; Grundprinzipien: task UUID).

The labels are silver labels. No human annotation was carried out. Every inferred field has a companion `<field>_quelle` that names its source, and the checks at the end of this card state how far each source can be trusted.

In this version the judgement fields of Benchathon and ZJS (Rechtsgebiete, Teilgebiete, Schwerpunkt, Landesrecht, Spezifität, Fallfragen, Prüfungsgegenstände) come from two LLM annotators, `claude-sonnet-5-5` and `gpt-5.6-luna`, each labelling all 596 tasks from the same prompt. Where they agree the value is `llm_konsens`; where they disagree, the rule-based value acts as tie-breaker (`llm_mehrheit`) and otherwise the value of Sonnet 5.5 is used (`llm_einzeln`). The rule-based derivations described below are the fallback and the tie-breaker. The models saw the task text, the solution and the solution outline, but not the title and not the provenance statements.

## Value conventions

- `unbekannt`: the field applies to the task but could not be determined.
- `entfaellt`: the field does not apply (for example Landesrecht in a case governed by federal law only).
- Lists are never empty; an undetermined list is `["unbekannt"]`.
- Numeric fields that could not be determined are null.

Sources (`*_quelle`): `datensatz` (label already in the dataset), `fundstelle`, `titel` (ZJS title prefix), `pdf_herkunft` (provenance statement in the ZJS article), `autoren_ort` (city in the ZJS author line), `regex_loesung`, `regel_bundesrecht`, `regel_normzitate`, `regel_fallfrage`, `regel_gliederung`, `grundprinzip`, `korpuskonstante`, `llm_konsens` (both LLM annotators agree), `llm_mehrheit` (annotators disagree, the one matching the rule-based value is used), `llm_einzeln` (one annotator only, or disagreement without tie-breaker: Sonnet 5.5's value).

## Fields

### Rechtsbereiche

| Field | Definition |
|---|---|
| `rechtsgebiet` | Level 1 as labelled in the dataset: Zivilrecht, Strafrecht, Öffentliches Recht, Sonstiges. |
| `rechtsgebiete` | All level-1 areas with an own examination in the solution (multi-valued). |
| `teilgebiete` | All level-2 areas examined in the solution, Schwerpunkt included (multi-valued): every area the task touches. Analysed as a multi-label variable next to the Schwerpunkt. |
| `schwerpunkt` | The one level-2 area the task is about (largest share of the solution; a general part only when no special area dominates). |
| `grundprinzip` | Grundprinzipien only: the doctrinal principle of the item (17 values). |

Level-2 taxonomy:

- Zivilrecht: `bgb_at` (BGB §§ 1-240), `schuldrecht_at` (BGB §§ 241-432), `vertragliche_schuldverhaeltnisse`, `gesetzliche_schuldverhaeltnisse`, `sachenrecht`, `familien_erbrecht`, `handels_gesellschaftsrecht`, `arbeitsrecht`, `zivilprozessrecht`
- Strafrecht: `strafrecht_at`, `personendelikte`, `vermoegensdelikte`, `urkunden_verkehrs_gemeingefahr`, `rechtspflege_amtsdelikte`, `strafprozessrecht`
- Öffentliches Recht: `staatsorganisationsrecht`, `grundrechte`, `allgemeines_verwaltungsrecht`, `polizei_ordnungsrecht`, `baurecht`, `kommunalrecht`, `europa_voelkerrecht`, `besonderes_verwaltungsrecht`

Rule-based derivation (`regel_normzitate`): all citations in the solution that name their statute are mapped to a level-2 area through paragraph ranges (BGB, StGB, GG, BVerfGG) or the statute itself. `schwerpunkt` is the special area with the largest citation share if it reaches 20%, otherwise the largest area; areas of the task's own Rechtsgebiet take precedence. `teilgebiete` are all areas with at least 15% of the citations and at least 3 citations. The general parts (BGB AT, Schuldrecht AT, Strafrecht AT, Allgemeines Verwaltungsrecht) only become the Schwerpunkt when no special area reaches the threshold. Grundprinzipien items are mapped from their principle by a fixed table.

Version 0.2.0 splits the 0.1.0 code `bgb_at_schuldrecht_at` into `bgb_at` and `schuldrecht_at`. The LLM labels were collected under the joint code and split afterwards by rule (`meta_rules.split_legacy_teilgebiete`): the Schwerpunkt goes to the part with more solution citations (ties to BGB AT); in `teilgebiete` each part with at least 3 citations, or holding the Schwerpunkt, is kept, and a task citing neither part keeps both. Grundprinzipien items are remapped by principle (AGB, Treu und Glauben, Vertragsfreiheit: Schuldrecht AT; the rest: BGB AT).

### Zeitpunkt der Aufgabenstellung

| Field | Definition |
|---|---|
| `jahr_veroeffentlichung`, `heft`, `seite`, `seite_bis` | ZJS: year, issue and pages of publication, from the Fundstelle. Benchathon and Grundprinzipien: 2026 as a corpus constant (year the tasks were written). |
| `semester_gestellt` | Semester in which the exam was actually set, where the article says so (for example `WiSe 2014/15`). |

### Art der Aufgabe

`art`: `klausur`, `hausarbeit`, `uebungsfall` (ZJS "Übungsfall" without further statement), `aktenvortrag`, `muendliche_pruefung`, `entscheidungsfrage` (Grundprinzipien Ja/Nein items), `unbekannt`. ZJS: from the title prefix, else from the provenance statement. `bearbeitungszeit` is given where stated.

### Bundesland

| Field | Definition |
|---|---|
| `landesrecht` | The Land whose law the solution applies (BW, BY, BE, BB, HB, HH, HE, MV, NI, NW, RP, SL, SN, ST, SH, TH), `fiktiv` (unnamed or fictitious Land, no specific Land law applied), `mehrere`, `entfaellt` (federal, EU or international law only), `unbekannt`. |
| `herkunft_bundesland` | Where the exam comes from: the Land of the university named in the article's provenance statement, else of the authors' institution (multi-valued when authors sit in several Länder). |

Rule-based derivation: Land statutes are recognised by their abbreviations and Land prefixes or suffixes (BayBO, PolG NRW, SächsPolG, Bavarian "Art." citations of GO or PAG) and by phrases such as "baden-württembergisches Recht"; courts and gazettes with the same prefixes are excluded. Outside Öffentliches Recht, and in Grundrechte, Staatsorganisationsrecht and Europa- / Völkerrecht, a missing signal is recorded as `entfaellt`; in administrative law as `unbekannt`.

### Länge

`zeichen_aufgabe`, `woerter_aufgabe`, `zeichen_loesung`, `woerter_loesung`: characters and whitespace-separated words of the task text and the reference solution, computed on the full text for all tasks including ZJS tasks whose text is not released. Grundprinzipien: Angabe = `fall` + `task`, Lösung = `reasoning`.

### Zielgruppe

| Field | Definition |
|---|---|
| `zielgruppe` | Stated level only: `anfaenger`, `zwischenpruefung` (Zwischenprüfung / kleiner Schein), `fortgeschrittene` (Fortgeschrittenenübung / großer Schein), `erstes_examen`, `zweites_examen`, `schwerpunktbereich`, `unbekannt`. From the ZJS title prefix (`titel`), else from the provenance statement in the article (`pdf_herkunft`). |

An LLM-estimated level was tried with both annotators and dropped: it agreed with the title-stated levels in only 41% and 36% of cases (kappa 0.17 and 0.11), and the two annotators agreed with each other in 43%. `schwerpunktbereich` is an addition to the requested scale: 42 ZJS tasks are university specialisation exams and fit none of the other levels. Semester-end and lecture-end exams are filed under `anfaenger`. Benchathon is set to `fortgeschrittene` as a corpus constant (confirmed by the author team), following the description in the paper ("intermediate difficulty, more demanding than introductory exercises, less complex than full first-state-exam problems"). Grundprinzipien has no level.

### Spezifität der Fragestellung

| Field | Definition |
|---|---|
| `spezifitaet` | 1 offen: neither addressee nor claim or remedy named ("Wie ist die Rechtslage?"). 2 gerichtet: parties, claim goal or remedy named ("Hat die Klage Erfolg?", "Strafbarkeit von A und T"). 3 eng: a specific norm, claim or single legal question named. |
| `n_fallfragen` | Number of separately asked questions. |
| `pruefungsausschluesse` | True if the Bearbeitervermerk excludes norms, claims or offences from the examination. |

Rule-based derivation (`regel_fallfrage`): the question block is cut from the task text at the Bearbeitervermerk-type marker (or the trailing question sentences) and classified by patterns. Grundprinzipien items are `3` by construction.

### Anzahl der geprüften Tatbestände / Anspruchsgrundlagen

| Field | Definition |
|---|---|
| `n_pruefungsgegenstaende` | Items examined in the solution under their own heading with their own scheme, including rejected ones. Zivilrecht: claimant, defendant and Anspruchsgrundlage combinations. Strafrecht: participant, offence and Tatkomplex combinations. Öffentliches Recht: remedies plus Ermächtigungsgrundlagen plus fundamental rights examined on the merits. |
| `n_pruefungsgegenstaende_klasse` | Binned: 1-2, 3-5, 6-10, >10. Use this for analysis. |
| `n_rechtsbehelfe`, `n_ermaechtigungsgrundlagen`, `n_grundrechte` | Öffentliches Recht breakdown, LLM stage only. |
| `n_gliederungspunkte`, `gliederungstiefe` | Number of headings and number of heading levels in the solution outline (ZJS). |
| `n_normzitate`, `normen_loesung` | Number of statute-naming citations in the solution and the up to 40 most cited norms. |

Rule-based derivation (`regel_gliederung`, ZJS only): the solution's heading outline is recovered from the source PDF, where headings sit on their own lines. Zivilrecht counts headings that open a claim ("Anspruch ... aus § ..."), otherwise norm-bearing headings at the shallowest level; Strafrecht counts norm-bearing headings at the shallowest level; Öffentliches Recht counts Zulässigkeit headings plus fundamental-rights headings. The count is an approximation and depends on the author's heading style. Benchathon has no line-preserving source and gets its count from the LLM stage only.

### Cohort and difficulty statements (ZJS)

`kohorte_notendurchschnitt_punkte`, `kohorte_durchfallquote_prozent`, `kohorte_n_teilnehmer`: results of the student cohort that wrote the exam, where the article reports them. `schwierigkeit_angegeben`: the article makes a statement about difficulty (the wording itself is not released).

### Housekeeping

`datenqualitaet`: flags such as `aufgabe_fehlt`, `titel_fehlerhaft`, `gliederung_nicht_erkannt`. `text_freigabe`: `frei` (Benchathon, Grundprinzipien), `strict` / `optimistic` (ZJS release variant in which the text is published), `keine`.

## Coverage (tasks with a determined value)

| Field | Benchathon (15) | ZJS (581) | Grundprinzipien (531) |
|---|---|---|---|
| Rechtsgebiet, lengths, year | 15 | 581 | 531 |
| Schwerpunkt / Teilgebiete | 15 | 581 | 531 |
| Semester of the exam | 0 | 256 | not applicable |
| Art | 15 (constant) | 576 | 531 (constant) |
| Zielgruppe (stated) | 15 (constant) | 479 | 0 |
| Landesrecht | 15 | 579 | 531 (not applicable) |
| Herkunft Bundesland | 15 (constant) | 574 | 0 |
| Spezifität, Fallfragen | 15 | 581 | 531 (constant) |
| Prüfungsgegenstände | 15 | 579 | not applicable |
| Cohort average grade | 0 | 104 | 0 |

In ZJS, 6 tasks carry more than one Rechtsgebiet and 460 carry more than one Teilgebiet.

Sources of the judgement fields (Benchathon + ZJS, 596 tasks): Schwerpunkt 470 konsens / 102 mehrheit / 24 einzeln; Landesrecht 570 / 19 / 7; Spezifität 461 / 106 / 29; Prüfungsgegenstände 456 / 87 / 51.

## Validation without human annotators

Agreement between the two LLM annotators (596 tasks):

| Field | Agreement | Cohen's kappa | Other |
|---|---|---|---|
| Schwerpunkt | 79% | 0.77 | |
| Teilgebiete | | | mean Jaccard 0.77 |
| Landesrecht | 96% | 0.88 | |
| Pruefungsausschluesse | 95% | 0.90 | |
| Prüfungsgegenstände (binned) | 77% | 0.68 | Spearman 0.89 on the raw count |
| Fallfragen | | | Spearman 0.94 |
| Spezifität | 77% | 0.38 | Spearman 0.43 |

Checks against statements the labelling did not see:

| Check | n | Agreement | Cohen's kappa |
|---|---|---|---|
| Zielgruppe: title prefix vs statement in the article (both present) | 220 | 84% | 0.79 |
| Rechtsgebiet by citation share vs dataset label | 573 | 98% | 0.97 |
| Schwerpunkt (final) vs sub-area named in the title | 70 | 86% | 0.84 |
| Title sub-area contained in Teilgebiete (final) | 70 | 94% | |
| Schwerpunkt, Sonnet 5.5 alone vs title | 70 | 86% | 0.84 |
| Schwerpunkt, Luna alone vs title | 70 | 84% | 0.83 |
| Schwerpunkt (rule) vs title | 69 | 80% | 0.78 |
| Landesrecht (final) vs rule, where the rule names a Land | 83 | 94% | 0.93 |
| Landesrecht on Benchathon Öffentliches Recht tasks (all Bavarian by construction), both annotators | 5 | 5 of 5 | |
| Zielgruppe estimate vs level stated in the title: Sonnet 5.5 / Luna | 340 | 41% / 36% | 0.17 / 0.11 |

Reading:

- Stated Zielgruppe: the article statement agrees with the title in 84% of the cases where both exist, so the 139 levels that come from the article alone carry roughly that reliability.
- Schwerpunkt, Teilgebiete, Landesrecht, Pruefungsausschluesse: the two annotators agree well with each other and with the independent references. Usable. Three of Sonnet's Landesrecht labels were enum slips (its own explanation names a different Land than the field); the rule-based tie-breaker catches them.
- Prüfungsgegenstände: the two annotators agree closely on the count (Spearman 0.89, 77% in the same class), so the count is usable at the class level. The rule-based count from the PDF outline is the weak one (kappa 0.30 against the LLMs) and is only a fallback.
- Spezifität: the annotators agree on the label in 77% of cases but with low kappa, because almost everything is "gerichtet" (2). Levels 1 and 3 are not reliable per task; the field is experimental.
- Estimated Zielgruppe: failed with both annotators and dropped from the release (see Zielgruppe above).

## Known limits

- Citation-based sub-areas see only citations that name their statute; solutions that establish "BGB" once and then cite bare paragraphs are sampled thinly.
- `herkunft_bundesland` from the author line is the authors' institution, which is usually but not always where the exam was set.
- Benchathon `zielgruppe` (fortgeschrittene) and `herkunft_bundesland` (BY) are corpus constants, confirmed by the author team on 2026-10-03.
- Three ZJS tasks have defective text (see `datenqualitaet`).
- For ZJS tasks whose text is not IP-cleared, only derived facts are in this file: no question text, no provenance sentences, no quotes.
