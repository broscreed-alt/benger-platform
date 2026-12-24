#!/usr/bin/env python3
"""Baut gesetze/*.md, aktualitaet.jsonl und aenderungen.md aus dem Archiv QuantLaw/gesetze-im-internet.

  git clone --depth 1 --filter=blob:none --no-checkout -b data \\
      https://github.com/QuantLaw/gesetze-im-internet ARCHIV
  # Vergleichsstände: git -C ARCHIV fetch --depth 1 --filter=blob:none origin refs/tags/TAG:refs/tags/TAG
  python3 gesetze_bauen.py ARCHIV
"""
import collections
import difflib
import json
import pathlib
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

HIER = pathlib.Path(__file__).resolve().parent
ROH = HIER.parents[1] / "raw"
STAENDE = ["2019-06-10", "2020-01-02", "2021-01-01", "2022-01-01", "2023-01-01", "2024-01-01", "2025-01-01",
           "2026-01-01"]
# Kürzel im Korpus -> mögliche Archivordner (Gesetze wechseln bei Neufassung den Ordner)
GESETZE = {
    "BGB": "bgb", "EGBGB": "bgbeg", "GG": "gg", "StGB": "stgb", "StPO": "stpo", "GVG": "gvg", "JGG": "jgg",
    "OWiG": "owig_1968", "BtMG": "btmg_1981", "KCanG": "kcang", "VStGB": "vstgb", "VwGO": "vwgo", "VwVfG": "vwvfg",
    "VwVG": "vwvg", "VwZG": "vwzg_2005", "BVerfGG": "bverfgg", "ZPO": "zpo", "FamFG": "famfg", "ZVG": "zvg",
    "GBO": "gbo", "InsO": "inso", "HGB": "hgb", "GmbHG": "gmbhg", "AktG": "aktg", "PartGG": "partgg",
    "WEG": "woeigg", "ErbbauRG": "erbbauv", "ProdHaftG": "prodhaftg prodhaftg_2026", "StVG": "stvg",
    "StVO": "stvo_2013", "AGG": "agg", "KSchG": "kschg", "TzBfG": "tzbfg", "BetrVG": "betrvg", "ArbGG": "arbgg",
    "BUrlG": "burlg", "EntgFG": "entgfg", "MiLoG": "milog", "NachwG": "nachwg", "GewO": "gewo", "BauGB": "bbaug",
    "BauNVO": "baunvo", "BImSchG": "bimschg", "VersG": "versammlg", "IfSG": "ifsg", "AO": "ao_1977",
    "UWG": "uwg_2004", "GWB": "gwb", "AufenthG": "aufenthg_2004", "PartG": "partg", "BWahlG": "bwahlg",
    "TierSchG": "tierschg",
}

# Das Archiv beginnt im Juni 2019. Wichtige ältere Reformen, von Hand gepflegt und NICHT abschließend:
# (letztes Jahr, in dem ein Fall noch auf altem Recht beruhen kann, Normen, Hinweis)
REFORMEN_VOR_2019 = [
    (2008, ["§ 19 GmbHG", "§ 30 GmbHG", "§ 32 GmbHG", "§ 64 GmbHG"], "MoMiG, in Kraft seit 1.11.2008"),
    (2009, ["* EGV"], "EGV seit 1.12.2009 durch AEUV/EUV ersetzt"),
    (2014, ["§ 312 BGB", "§ 355 BGB", "§ 356 BGB", "§ 357 BGB"], "Verbraucherrechte-Richtlinie, seit 13.6.2014"),
    (2014, ["§ 286 BGB", "§ 288 BGB"], "Zahlungsverzug, seit 29.7.2014"),
    (2015, ["* EuGVVO"], "Brüssel Ia-VO (EU) 1215/2012 mit neuer Zählung, seit 10.1.2015"),
    (2016, ["§ 177 StGB", "§ 179 StGB"], "Reform des Sexualstrafrechts, seit 10.11.2016"),
    (2017, ["§ 113 StGB", "§ 114 StGB"], "Tätlicher Angriff als eigener Tatbestand, seit 30.5.2017"),
    (2017, ["§ 73 StGB", "§ 74 StGB"], "Reform der Vermögensabschöpfung, seit 1.7.2017"),
    (2017, ["§ 244 StGB"], "Abs. 4 Privatwohnungseinbruch, seit 22.7.2017"),
    (2018, ["§ 439 BGB", "§ 478 BGB"], "Kaufrechtliche Mängelhaftung, seit 1.1.2018"),
    (2018, ["§ 651 BGB"], "Reiserecht (§§ 651a ff.) seit 1.7.2018 und Bauvertragsrecht seit 1.1.2018"),
]


def git(archiv, *args):
    return subprocess.run(["git", "-C", archiv, *args], check=True, capture_output=True).stdout


def text_von(knoten):
    """XML-Inhalt als Klartext; Absätze und Aufzählungspunkte in eigenen Zeilen."""
    teile = []

    def lauf(k):
        if k.tag in ("P", "DT", "row", "BR", "Title"):
            teile.append("\n")
        teile.append(re.sub(r"\s+", " ", k.text or ""))
        for kind in k:
            lauf(kind)
            teile.append(re.sub(r"\s+", " ", kind.tail or ""))
        if k.tag in ("DT", "entry"):
            teile.append(" ")
        if k.tag in ("DL", "table"):
            teile.append("\n")

    lauf(knoten)
    zeilen = (re.sub(r" +", " ", z).strip() for z in "".join(teile).split("\n"))
    return "\n\n".join(z for z in zeilen if z)


def lies(archiv, stand, ordner):
    """-> (Standangabe, {'§ 433': (Titel, Text)}) oder None, wenn das Gesetz im Stand fehlt."""
    for o in reversed(ordner.split()):
        namen = git(archiv, "ls-tree", "-r", "--name-only", stand, f"data/items/{o}/").decode().split("\n")
        xml = [n for n in namen if n.endswith(".xml")]
        if xml:
            break
    else:
        return None
    wurzel = ET.fromstring(git(archiv, "show", f"{stand}:{xml[0]}"))
    angabe = "; ".join(
        s.findtext("standkommentar") or "" for s in wurzel.iter("standangabe") if s.findtext("standtyp") == "Stand"
    )
    normen = {}
    for n in wurzel.iter("norm"):
        bez = re.sub(r"\s+", " ", n.findtext("metadaten/enbez") or "").strip()
        inhalt = n.find("textdaten/text/Content")
        if not re.match(r"(§§?|Art)", bez):
            continue
        titel = n.find("metadaten/titel")
        titel = re.sub(r"\s+", " ", "".join(titel.itertext())).strip() if titel is not None else ""
        text = text_von(inhalt) if inhalt is not None else ""
        bez = re.sub(r"^Art(?:ikel|\.)?\s*", "Art. ", bez)
        if bez.startswith("§§") or re.search(r"\d (bis|und|,) ?\d", bez):
            # Sammeleintrag wie "§§ 1896 bis 1908k (weggefallen)" auf Einzelnormen verteilen
            z = [int(x) for x in re.findall(r"\d+", bez)]
            einzeln = range(z[0], z[-1] + 1) if " bis " in bez and len(z) > 1 else z
            zeichen = "Art." if bez.startswith("Art") else "§"
            for i in einzeln:
                normen.setdefault(f"{zeichen} {i}", (titel, text))
            continue
        normen[bez] = (titel, text)
    return angabe, normen


def kern(norm):
    """Vergleichsform: Text ohne Zeichensetzung; None = es gibt keinen geltenden Text."""
    if norm is None:
        return None
    titel, text = norm
    if not text or re.fullmatch(r"[(\s]*(weggefallen|aufgehoben)[)\s]*", text) or re.search(
        r"^\(?(weggefallen|aufgehoben)", titel
    ):
        return None
    return re.sub(r"\W+", "", text).lower()


def unterschied(alt, neu):
    """-> (Zahl geänderter Wörter, kurze Gegenüberstellung)"""
    a, b = alt.split(), neu.split()
    anzahl, stellen = 0, []
    for art, i, j, u, v in difflib.SequenceMatcher(None, a, b, False).get_opcodes():
        if art != "equal":
            anzahl += max(j - i, v - u)
            stellen.append([" ".join(x[:40]) + (" …" if len(x) > 40 else "") for x in (a[i:j], b[u:v])])
    return anzahl, stellen


def main():
    archiv = sys.argv[1]
    datum = git(archiv, "log", "-1", "--format=%cs", "data").decode().strip()
    heute, frueher = {}, collections.defaultdict(dict)
    ziel = HIER / "gesetze"
    uebersicht = []
    for kuerzel, ordner in GESETZE.items():
        angabe, normen = lies(archiv, "data", ordner)
        heute[kuerzel] = normen
        kopf = (f"# {kuerzel}\n\n- Archivstand: {datum}\n- Standangabe: {angabe or 'keine'}\n- Quelle: "
                f"https://www.gesetze-im-internet.de/{ordner.split()[-1]}/ (konsolidierte, nicht amtliche Fassung)\n")
        koerper = "".join(f"\n## {b} {kuerzel}{' – ' + t if t else ''}\n\n{x or '(kein Text)'}\n"
                          for b, (t, x) in normen.items())
        (ziel / f"{kuerzel}.md").write_text(kopf + koerper, encoding="utf-8")
        uebersicht.append(f"| {kuerzel} | {len(normen)} | {angabe or 'keine Angabe'} |")
        for s in STAENDE:
            alt = lies(archiv, s, ordner)
            if alt:
                frueher[s][kuerzel] = alt[1]
    (ziel / "README.md").write_text(
        f"# Gesetzestexte (Bundesrecht)\n\nArchivstand: **{datum}**. Quelle: gesetze-im-internet.de über das Archiv "
        "https://github.com/QuantLaw/gesetze-im-internet. Konsolidierte Fassungen; verbindlich ist allein das "
        "Bundesgesetzblatt. Nicht von Hand ändern, sondern mit `../gesetze_bauen.py` neu erzeugen.\n\n"
        "| Gesetz | Normen | Stand |\n|---|---:|---|\n" + "\n".join(uebersicht) + "\n", encoding="utf-8")

    zeilen, zahl, diffs = [], collections.Counter(), {}
    for name in ("benchathon", "zjs"):
        for roh in open(ROH / f"{name}.jsonl", encoding="utf-8"):
            if not roh.strip():
                continue
            r = json.loads(roh)
            jahr = r["jahr_veroeffentlichung"]
            stand = next((s for s in reversed(STAENDE) if int(s[:4]) <= jahr), STAENDE[0])
            entfallen, geaendert, neu, reform = [], [], [], []
            for norm in r["normen_loesung"] or []:
                bez, _, kuerzel = norm.rpartition(" ")
                reform += [f"{norm}: {h}" for bis, ns, h in REFORMEN_VOR_2019
                           if jahr <= bis and (norm in ns or f"* {kuerzel}" in ns)]
                if kuerzel not in heute:
                    continue
                jetzt = kern(heute[kuerzel].get(bez))
                damals = kern(frueher[stand].get(kuerzel, {}).get(bez))
                if jetzt is None and damals is not None:
                    entfallen.append(norm)
                elif jetzt is None:
                    # Die Metadaten lassen Buchstaben weg ("§ 248b StGB" -> "§ 248 StGB").
                    if not any(re.fullmatch(re.escape(bez) + "[a-z]+", b) for b in heute[kuerzel]):
                        neu.append(norm)
                elif damals is None:
                    geaendert.append([norm, -1])
                elif damals != jetzt:
                    if (stand, norm) not in diffs:
                        diffs[stand, norm] = unterschied(frueher[stand][kuerzel][bez][1], heute[kuerzel][bez][1])
                    if diffs[stand, norm][0]:
                        geaendert.append([norm, diffs[stand, norm][0]])
            zeilen.append(dict(task_key=r["task_key"], jahr=jahr, vergleichsstand=stand,
                               entfallen=entfallen, geaendert=geaendert, unklar=neu, reform_vor_2019=reform))
            zahl["entfallen"] += bool(entfallen)
            zahl["geaendert"] += bool(geaendert)
            zahl["unklar"] += bool(neu)
            zahl["reform_vor_2019"] += bool(reform)
    with open(HIER / "aktualitaet.jsonl", "w", encoding="utf-8") as aus:
        aus.writelines(json.dumps(z, ensure_ascii=False) + "\n" for z in zeilen)
    aeltester = {}
    for (stand, norm), d in sorted(diffs.items()):
        aeltester.setdefault(norm, (stand, d))
    with open(HIER / "aenderungen.md", "w", encoding="utf-8") as aus:
        aus.write(f"# Geänderte Normen im Korpus\n\nWortlautvergleich bis {datum}, je Norm ab dem ältesten im Korpus "
                  "benötigten Stand. Lange Stellen gekürzt; maßgeblich ist `gesetze/`. Erzeugt mit "
                  "`gesetze_bauen.py`.\n")
        for norm, (stand, (anzahl, stellen)) in sorted(aeltester.items(), key=lambda x: (x[0].split()[-1],
                                                       int(re.search(r"\d+", x[0])[0]))):
            if anzahl:
                aus.write(f"\n## {norm} (seit {stand}, {anzahl} Wörter)\n\n")
                aus.writelines(f"- alt: {a or '–'} | neu: {b or '–'}\n" for a, b in stellen[:8])
    print(datum, len(GESETZE), "Gesetze,", sum(map(len, heute.values())), "Normen;", len(zeilen), "Fälle", dict(zahl))


if __name__ == "__main__":
    main()
