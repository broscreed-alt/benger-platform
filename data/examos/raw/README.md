# BenGER v2.1: tasks with metadata

The tasks of the BenGER benchmark, Benchathon (15 tasks), ZJS (581) and Grundprinzipien (531), with their texts and the enriched task metadata, one row per task. Model generations, evaluations and human annotations are in `benger-v2.1.zip` of the same deposit.

- `<subset>.jsonl`: one task per line, lists kept.
- `<subset>.csv`: the same rows, lists joined with `|`.
- `DATA_CARD.md`: definition of every metadata field and how far each source can be trusted.

Columns: `corpus`, `task_key` (join key to the complete data, as in the data card) and `task_id`, then the texts of the subset (Benchathon: `sachverhalt`, `musterlösung`; ZJS: `Titel`, `Autoren`, `Fundstelle`, `Aufgabe`, `Musterlösung`; Grundprinzipien: `Grundprinzip`, `fall`, `task`, `binary_solution`, `reasoning`, `Autoren`), then the metadata. The metadata are silver labels from rules and two LLM annotators, without human annotation.

ZJS texts are included only for the 198 cases whose authors approved reuse (`text_freigabe = strict`). For the other cases `Aufgabe` and `Musterlösung` hold the ZJS search URL (https://www.zjs-online.com/index.php?sektion=3); title, Fundstelle and all metadata are kept. Authors who asked for anonymisation appear as "Anonymisiert".

Companion paper: arXiv:2605.28183. Source code: https://github.com/SebastianNagl/benger-platform. License: CC BY 4.0; ZJS case texts remain the copyright of their authors and the journal. Please cite the dataset (`CITATION.cff`) and the companion paper.
