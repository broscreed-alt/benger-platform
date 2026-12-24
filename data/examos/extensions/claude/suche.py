#!/usr/bin/env python3
"""ExamOS-Fallsuche: lokal, kostenlos, nur Python-Standardbibliothek.

Durchsucht die 1.127 BenGER-Aufgaben und, falls vorhanden, den privaten
ZJS-Korpus. Gibt nur Fundstellen und Dateipfade aus, nie Volltexte.

  python3 suche.py --datei sachverhalt.txt --normen "§ 812 BGB, § 985 BGB"
  python3 suche.py --text "Bote übergibt Kaufangebot verfälscht" --gebiet Zivilrecht
  python3 suche.py --selbsttest
"""
import argparse
import collections
import json
import math
import os
import pathlib
import re

EXAMOS = pathlib.Path(__file__).resolve().parents[2]
PRIVAT_STANDARD = EXAMOS.parents[2] / "examos-private-corpus"
STOPP = set(
    "der die das den dem des ein eine einen einem einer eines und oder aber ist sind war hat haben wird "
    "werden kann nicht auch auf aus bei bis für mit nach von vor zu zum zur im in an am als wie dass sich "
    "sie er es ihr ihm ihn sein seine ihre daher dabei durch über unter wenn so nur noch da dies diese "
    "dieser dieses diesem diesen abs satz nr zjs".split()
)


def woerter(text):
    text = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", text).lower()
    # Praefix-Stemming: einfach, aber für deutsche Flexion ausreichend.
    return [w[:9] for w in re.findall(r"[a-zäöüß]{3,}", text) if w not in STOPP]


def norm_menge(text):
    treffer = re.findall(
        r"(§|Art\.)\s*(\d+[a-z]?)[^§;,\n]{0,40}?\b([A-ZÄÖÜ][A-Za-zÄÖÜäöü]*[A-ZÄÖÜ][A-Za-z]*)\b", text
    )
    return {f"{zeichen} {nummer} {gesetz}" for zeichen, nummer, gesetz in treffer}


def lade(privat):
    privat_dateien = {p.stem: p for p in privat.glob("zjs/**/*.md")} if privat.is_dir() else {}
    faelle = []
    for name in ("benchathon", "zjs", "grundprinzipien"):
        with open(EXAMOS / "raw" / f"{name}.jsonl", encoding="utf-8") as datei:
            for zeile in filter(str.strip, datei):
                r = json.loads(zeile)
                key = r["task_key"]
                gebiet, schwerpunkt = r["rechtsgebiet"], r["schwerpunkt"]
                slug = re.sub(r"[ _]", "-", f"{gebiet}--{schwerpunkt}".lower())
                for alt, neu in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
                    slug = slug.replace(alt, neu)
                ort, zugang = f"data/examos/corpus/{slug}.md", "öffentlich"
                if name == "zjs":
                    text = f"{r['Aufgabe']}\n{r['Musterlösung']}"
                    if r["Aufgabe"].startswith("http"):
                        pfad = privat_dateien.get(key)
                        text = pfad.read_text(encoding="utf-8") if pfad else ""
                        zugang = "privat" if pfad else "NUR METADATEN"
                        ort = str(pfad.relative_to(privat)) if pfad else ort
                elif name == "benchathon":
                    text = f"{r['sachverhalt']}\n{r['musterlösung']}"
                else:
                    text = f"{r['fall']}\n{r['task']}\n{r['reasoning']}"
                titel = r.get("Titel") or r.get("Grundprinzip") or key
                faelle.append(
                    dict(key=key, corpus=name, titel=titel, gebiet=gebiet, schwerpunkt=schwerpunkt, ort=ort,
                         zugang=zugang, normen=set(r["normen_loesung"] or []),
                         tf=collections.Counter(woerter(f"{titel}\n{text}")))
                )
    return faelle


class Suche:
    def __init__(self, faelle):
        self.faelle = faelle
        self.df = collections.Counter(w for f in faelle for w in f["tf"])
        self.ndf = collections.Counter(n for f in faelle for n in f["normen"])
        self.laenge = sum(sum(f["tf"].values()) for f in faelle) / len(faelle)

    def ranke(self, text, normen=(), gebiet=None, ohne=None):
        """BM25 über Volltext plus IDF-gewichtete Normübereinstimmung."""
        anzahl, frage, normen = len(self.faelle), set(woerter(text)), set(normen)
        punkte = []
        for f in self.faelle:
            if f["key"] == ohne or (gebiet and f["gebiet"] != gebiet):
                continue
            k = 1.2 * (0.25 + 0.75 * sum(f["tf"].values()) / self.laenge)
            wert = sum(
                math.log(1 + (anzahl - self.df[w] + 0.5) / (self.df[w] + 0.5)) * f["tf"][w] * 2.2 / (f["tf"][w] + k)
                for w in frage if w in f["tf"]
            )
            gemeinsam = normen & f["normen"]
            wert += 3 * sum(math.log(1 + anzahl / self.ndf[n]) for n in gemeinsam)
            punkte.append((wert, f, sorted(gemeinsam)))
        return sorted(punkte, key=lambda p: -p[0])


def selbsttest(suche):
    print("Bestand:", dict(collections.Counter(f["corpus"] for f in suche.faelle)), "gesamt", len(suche.faelle))
    print("Zugang:", dict(collections.Counter(f["zugang"] for f in suche.faelle)))
    with open(EXAMOS / "raw/benchathon.jsonl", encoding="utf-8") as datei:
        proben = [json.loads(z) for z in datei if z.strip()]
    gebiet = schwerpunkt = 0
    for r in proben:
        # Nur der Sachverhalt, ohne Lösung und ohne Normen; der Fall selbst ist ausgeschlossen.
        top = [f for _, f, _ in suche.ranke(r["sachverhalt"], ohne=r["task_key"])[:5]]
        gebiet += sum(f["gebiet"] == r["rechtsgebiet"] for f in top)
        schwerpunkt += any(f["schwerpunkt"] in r["teilgebiete"] for f in top)
    print(f"Top-5 im richtigen Rechtsgebiet: {gebiet}/{5 * len(proben)}")
    print(f"Mindestens ein Top-5-Treffer mit passendem Teilgebiet: {schwerpunkt}/{len(proben)}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--text", default="")
    p.add_argument("--datei", type=pathlib.Path)
    p.add_argument("--normen", default="", help='z. B. "§ 812 BGB, Art. 5 GG"')
    p.add_argument("--gebiet", choices=["Zivilrecht", "Strafrecht", "Öffentliches Recht", "Sonstiges"])
    p.add_argument("--top", type=int, default=10)
    p.add_argument("--privat", type=pathlib.Path,
                   default=pathlib.Path(os.environ.get("EXAMOS_PRIVAT", PRIVAT_STANDARD)))
    p.add_argument("--selbsttest", action="store_true")
    a = p.parse_args()
    suche = Suche(lade(a.privat))
    if a.selbsttest:
        return selbsttest(suche)
    text = a.text + ("\n" + a.datei.read_text(encoding="utf-8") if a.datei else "")
    if not (text.strip() or a.normen):
        p.error("--text, --datei oder --normen angeben")
    treffer = suche.ranke(text, norm_menge(a.normen) | norm_menge(text), a.gebiet)
    # Kurze Grundprinzipien getrennt ausgeben, sonst verdrängen sie die Klausuren (oder umgekehrt).
    for name, gruppe in (("Klausuren", ("zjs", "benchathon")), ("Grundprinzipien", ("grundprinzipien",))):
        print(f"\n## {name}")
        for wert, f, gemeinsam in [t for t in treffer if t[1]["corpus"] in gruppe][: a.top]:
            print(f"{wert:7.1f}  {f['key']}  [{f['zugang']}]  {f['titel']}")
            print(f"         {f['gebiet']} / {f['schwerpunkt']}  ->  {f['ort']}")
            if gemeinsam:
                print(f"         Normen: {'; '.join(gemeinsam[:12])}")


if __name__ == "__main__":
    main()
