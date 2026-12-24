# Blindtest: Auswertung

Sechs Benchathon-Fälle, je zwei pro Rechtsgebiet. `loesungsskizzen.md` wurde committet, bevor die Musterlösungen geöffnet wurden. Verglichen wurden Lösungsskizzen, keine ausformulierten Gutachten.

**Einschränkung:** Claude hat sich selbst bewertet, die Stichprobe ist klein und das Modell kann die veröffentlichten Fälle aus dem Training kennen. Das Ergebnis zeigt Lücken im Vorgehen. Es ist keine Note und keine Prognose für das Examen.

| Fall | Teilfrage | Ergebnis gegenüber Musterlösung |
|---|---|---|
| benchathon_02 | Herausgabe des Buchs | gleich |
| benchathon_02 | Eigentum an der Katze | gleich |
| benchathon_04 | Zahlung von 130 € | gleich |
| benchathon_07 | Rückzahlung | gleich |
| benchathon_10 | Zugang zur Halle | gleich |
| benchathon_12 | H, Tropfen | teilweise: § 224 I Nr. 3 bejaht, Muster verneint |
| benchathon_12 | Z, E-Scooter | gleich |
| benchathon_12 | H, E-Scooter | **anders**: § 316 bejaht, Muster verneint |
| benchathon_12 | Öffentlichkeit | gleich |
| benchathon_14 | Tat 1, L | teilweise: § 306a vollendet statt versucht; Versuch § 306 I Nr. 4 übersehen |
| benchathon_14 | Tat 1, F | teilweise: Folgefehler aus L, Irrtumsstreit gleich gelöst |
| benchathon_14 | Tat 2 | gleich |
| benchathon_14 | Festnahme | gleich |

**9 gleich, 3 teilweise, 1 anders.** Alle Abweichungen liegen im Strafrecht.

## Echte Lücken

1. **Versuch am verfehlten Objekt übersehen** (14): Der BMW stand in der anderen Garage, §§ 306 I Nr. 4, 22, 23 I waren zu prüfen.
2. **Streit um den Grenzwert nicht erkannt** (12): Ob für E-Scooter 1,1 ‰ oder 1,6 ‰ gilt, entscheidet bei H mit 1,1 ‰ den Fall. Die Skizze setzte 1,1 ‰ ohne Diskussion voraus.
3. **Kleinere Auslassungen:** vertraglicher Anspruch aus § 598 BGB vor § 861 und der ausdrückliche Dolo-agit-Einwand (02), Angemessenheit der Gegenleistung (07), § 113 StPO (14).

## Vertretbare Abweichungen

- § 224 I Nr. 3 bei heimlich beigebrachten K.-o.-Tropfen und die Vollendung des § 306a I Nr. 1 bei gemischt genutzten Gebäuden sind Streitfragen. Eine abweichende Musterlösung ist dort kein Beleg für einen Fehler, der Streit muss aber dargestellt werden.
- Für § 316 nennt die Musterlösung selbst die Gegenansicht „gut vertretbar“.

## Folge für den Ablauf

Die Lücken stehen jetzt als Pflichtkontrolle in `data/examos/SEARCH.md`. Die übrigen neun Benchathon-Fälle bleiben für einen späteren Test ungelesen.
