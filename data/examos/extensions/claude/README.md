# ExamOS-Erweiterungen – Claude
Claude nutzt den Korpus ausschließlich nach dem verbindlichen Ablauf in ../../SEARCH.md: INDEX, relevanter Schwerpunkt, normen_loesung, Grundprinzipien, vergleichbare Musterlösungen Satz für Satz, eigenes Gutachten, task_key zitieren.
Neue Fälle hier nur als eigene Dateien nach ../TEMPLATE.md ablegen und nur, wenn sie original oder lizenziert sind, mit Herkunft (Provenienz), Lizenz, Sachverhalt, Musterlösung und Metadaten. BenGER-Originale in ../../raw/ und corpus/ niemals überschreiben, verändern oder als eigene Fälle ausgeben.

## Zugriffsstatus (geprüft am 24.12.2026)

| Repo | Lesen | Geprüfter Stand |
|---|---|---|
| `broscreed-alt/benger-platform` (öffentlich) | ja, per Git | `examos/ai-collaboration`, Commit `92cefa3` |
| `broscreed-alt/examos-private-corpus` (privat) | ja, per Git | `main`, Commit `4943a54` |

Selbst nachgezählt, nicht aus den INDEX-Angaben übernommen:

- **Öffentlich: 1.127 Aufgaben** = 15 Benchathon + 581 ZJS + 531 Grundprinzipien. Rohdaten und INDEX stimmen überein, alle `task_key` sind eindeutig und stehen in der jeweils verlinkten Schwerpunkt-Datei.
- **Privat: 383 ZJS-Volltexte.** Alle Schlüssel kommen auch im öffentlichen INDEX vor.
- **Zusammenhang:** Bei 383 der 581 öffentlichen ZJS-Einträge steht statt Aufgabe und Lösung nur ein Link. Im öffentlichen Repo sind also 744 Aufgaben mit Text lesbar, erst mit dem privaten Repo alle 1.127.

## Werkzeuge

| Datei | Zweck |
|---|---|
| `suche.py` | Fallsuche über beide Korpora, Gesetzestext mit `--norm`, Warnung bei geändertem Recht |
| `gesetze/` | 52 Bundesgesetze im Volltext, Archivstand 13.12.2026 |
| `aenderungen.md` | Wortlautvergleich der zitierten Normen, alt gegen neu |
| `aktualitaet.jsonl` | dieselbe Prüfung je Fall |
| `landesrecht_nrw.md` | geltende Fassungen auf recht.nrw.de |
| `blindtest/` | sechs Fälle blind gelöst und mit den Musterlösungen verglichen |
| `gesetze_bauen.py` | erzeugt `gesetze/`, `aenderungen.md` und `aktualitaet.jsonl` neu |

```
python3 data/examos/extensions/claude/suche.py --datei sachverhalt.txt --normen "§ 812 BGB, § 985 BGB"
python3 data/examos/extensions/claude/suche.py --norm "§ 434 BGB" --norm "Art. 94 GG"
python3 data/examos/extensions/claude/suche.py --selbsttest
```

- Alles läuft lokal, ohne API, GPU oder Zusatzpakete. Volltexte von Fällen werden nie ausgegeben.
- Das private Repo wird neben diesem Repo erwartet, sonst `--privat PFAD` oder `EXAMOS_PRIVAT` setzen. Fehlt es, erscheinen 383 Fälle als `NUR METADATEN`.
- Rangfolge: BM25 über die Volltexte plus gewichtete Übereinstimmung mit `normen_loesung`.
- Selbsttest mit den 15 Benchathon-Sachverhalten: 69 von 75 Top-5-Treffern im richtigen Rechtsgebiet. Das misst thematische Nähe, nicht die Qualität eines Gutachtens.

## Grenzen der Aktualitätsprüfung

- Das Gesetzesarchiv beginnt im Juni 2019. Frühere Reformen stehen nur als kurze, nicht abschließende Liste in `gesetze_bauen.py`.
- Verglichen wird der Wortlaut. Geänderte Rechtsprechung erkennt die Prüfung nicht.
- Eine Warnung heißt „prüfen“, nicht „Lösung falsch“. Keine Warnung heißt nicht „Lösung aktuell“.
- `normen_loesung` lässt Buchstaben weg (§ 248b StGB steht als § 248 StGB). Änderungen an a-, b- und c-Paragrafen werden deshalb nicht gemeldet.
- EU-Recht und Landesrecht sind nicht im Volltext enthalten.

## Ablauf bei unbekanntem Sachverhalt

1. Sachverhalt vollständig lesen, Fallfragen und Bearbeitervermerk markieren.
2. Rechtsgebiet, Schwerpunkt, Teilgebiete und mögliche Normen bestimmen.
3. Mit `suche.py` eine Trefferliste holen, dann die Schwerpunkt-Dateien und Grundprinzipien öffnen.
4. Die besten Musterlösungen Satz für Satz lesen: Gliederung, Tatbestände, Probleme, Argumente, Gegenargumente, Ergebnisse.
5. Eigenes Gutachten aus Gesetz, Systematik und Sachverhalt ableiten, abgelehnte Ansprüche und Tatbestände eingeschlossen.
6. Quellen mit `task_key` und Fundstelle nennen, Unsicherheiten markieren. Normen im geltenden Wortlaut nachschlagen und die Pflichtkontrolle in `SEARCH.md` abarbeiten.

## Browser-Workflow

- Git ist der Hauptweg. Der Cloud Browser dient zur Sichtprüfung auf GitHub.
- Ohne Anmeldung zeigt GitHub das private Repo als 404. Das heißt nicht, dass es fehlt.
- Ma meldet sich selbst im Browser an. Passwörter, Tokens und 2FA-Codes gehören nie in den Chat.

## Offene Punkte

- NRW-Landesrecht im Volltext fehlt.
- Neun Benchathon-Fälle sind noch nicht blind getestet, eine unabhängige Bewertung fehlt.
- Bei 533 Einträgen ist `normen_loesung` leer, darunter die Grundprinzipien. Dort hilft nur die Textsuche.
- Rechtsgebiet, Schwerpunkt und Normen sind laut `raw/README.md` automatisch vergebene Angaben ohne menschliche Prüfung. Im Zweifel auch Nachbargebiete durchsuchen.
