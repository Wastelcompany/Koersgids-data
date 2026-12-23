#!/usr/bin/env python3
"""Maakt en controleert wielernieuws.xml, de berichtenlijst voor het blok Wielernieuws in Katern.

Gebruik:
  python3 tools/wielernieuws.py add bericht.json   # zet het bericht van een dag erin en controleert
  python3 tools/wielernieuws.py check              # controleert wielernieuws.xml

bericht.json (alles in het Nederlands, in eigen woorden):
{
  "datum": "2026-12-23",                 dag van het bericht (Europe/Amsterdam)
  "tijd": "21:14",                       tijd van samenstellen (Europe/Amsterdam)
  "intro": "Een of twee zinnen over het belangrijkste van de dag.",
  "uitslagen": [                         mag leeg zijn
    {"kop": "Azencross Loenhout, vrouwen (woensdag)",
     "regels": ["1. Naam · 46:27", "2. Naam · +0:12"],
     "bron": "WielerFlits", "url": "https://..."}
  ],
  "nieuws": [
    {"kop": "Korte kop", "tekst": "Een of twee zinnen.", "bron": "Sporza", "url": "https://..."}
  ]
}

Nog eens toevoegen op dezelfde datum geeft een apart bericht (aanvulling); er wordt niets vervangen.
Een nieuwslink of uitslagkop die al in een bericht staat, wordt geweigerd. De laatste 14 berichten blijven staan.
Een bericht krijgt geen <link>, zodat Katern er geen webpagina overheen haalt.
"""
import datetime
import html
import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo

BESTAND = pathlib.Path(__file__).resolve().parent.parent / "wielernieuws.xml"
ATOM = "http://www.w3.org/2005/Atom"
BEWAAR = 14
TZ = ZoneInfo("Europe/Amsterdam")
DAGEN = ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"]
MAANDEN = ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus",
           "september", "oktober", "november", "december"]


def fout(tekst):
    print("FOUT:", tekst)
    sys.exit(1)


def veld(waarde, naam, maximum):
    if not isinstance(waarde, str) or not waarde.strip():
        fout(f"{naam} mist")
    waarde = " ".join(waarde.split())
    if len(waarde) > maximum:
        fout(f"{naam} is langer dan {maximum} tekens")
    return waarde


def link(waarde, naam):
    if not isinstance(waarde, str) or not re.fullmatch(r"https://[^\s\"'<>]{4,500}", waarde):
        fout(f"{naam} is geen https-adres")
    return waarde


def a(url, tekst):
    return f'<a href="{html.escape(url)}">{html.escape(tekst)}</a>'


def inhoud(bericht, eerder):
    koppen = set()
    gedeelde_links = set(re.findall(r'href="([^"]+)"', eerder))
    gedeelde_koppen = {k.lower() for k in re.findall(r"<h3>(.*?)</h3>", eerder)}

    def kop(waarde, naam):
        waarde = veld(waarde, naam, 120)
        # Katern laat een blok met dezelfde tekst als een eerder blok weg.
        if waarde.lower() in koppen or waarde.lower() in {"uitslagen", "nieuws"}:
            fout(f"{naam} '{waarde}' komt twee keer voor")
        koppen.add(waarde.lower())
        return html.escape(waarde)

    delen = [f"<p>{html.escape(veld(bericht.get('intro'), 'intro', 300))}</p>"]
    uitslagen = bericht.get("uitslagen") or []
    nieuws = bericht.get("nieuws") or []
    if not uitslagen and not nieuws:
        fout("geen uitslagen en geen nieuws: maak dan geen bericht")
    if len(uitslagen) > 12 or len(nieuws) > 8:
        fout("te veel onderdelen (hoogstens 12 uitslagen en 8 nieuwsberichten)")
    if uitslagen:
        delen.append("<h2>Uitslagen</h2>")
    for i, u in enumerate(uitslagen):
        p = f"uitslagen[{i}]"
        regels = u.get("regels")
        if not isinstance(regels, list) or not 1 <= len(regels) <= 10:
            fout(f"{p}.regels moet 1 tot 10 regels hebben")
        lijst = "<br>".join(html.escape(veld(r, f"{p}.regels", 100)) for r in regels)
        bron = veld(u.get("bron"), f"{p}.bron", 60)
        if html.escape(veld(u.get("kop"), f"{p}.kop", 120)).lower() in gedeelde_koppen:
            fout(f"{p}: de uitslag '{u['kop']}' is al eerder gedeeld, haal hem weg")
        delen.append(f"<h3>{kop(u.get('kop'), p + '.kop')}</h3>"
                     f"<p>{lijst}<br>{a(link(u.get('url'), p + '.url'), 'Bron: ' + bron)}</p>")
    if nieuws:
        delen.append("<h2>Nieuws</h2>")
    for i, n in enumerate(nieuws):
        p = f"nieuws[{i}]"
        bron = veld(n.get("bron"), f"{p}.bron", 60)
        if html.escape(link(n.get("url"), f"{p}.url")) in gedeelde_links:
            fout(f"{p}: {n['url']} is al eerder gedeeld, haal dit bericht weg")
        delen.append(f"<h3>{kop(n.get('kop'), p + '.kop')}</h3>"
                     f"<p>{html.escape(veld(n.get('tekst'), p + '.tekst', 500))}<br>"
                     f"{a(link(n.get('url'), p + '.url'), 'Lees volledig bij ' + bron)}</p>")
    return "".join(delen)


def lees():
    """Geeft {sleutel: (tijdstip, titel, html)} van wat er al staat; de sleutel is de datum, soms met achtervoegsel."""
    if not BESTAND.exists():
        return {}
    berichten = {}
    for entry in ET.parse(BESTAND).getroot().findall(f"{{{ATOM}}}entry"):
        datum = entry.findtext(f"{{{ATOM}}}id", "").removeprefix("wielernieuws-")
        berichten[datum] = (
            entry.findtext(f"{{{ATOM}}}published", ""),
            entry.findtext(f"{{{ATOM}}}title", ""),
            entry.findtext(f"{{{ATOM}}}content", ""),
        )
    return berichten


def schrijf(berichten):
    datums = sorted(berichten, key=lambda k: berichten[k][0], reverse=True)[:BEWAAR]
    regels = [
        '<?xml version="1.0" encoding="utf-8"?>',
        f'<feed xmlns="{ATOM}">',
        "<title>Wielernieuws</title>",
        "<id>wielernieuws</id>",
        f"<updated>{berichten[datums[0]][0]}</updated>",
    ]
    for datum in datums:
        tijdstip, titel, tekst = berichten[datum]
        regels += [
            "<entry>",
            f"<id>wielernieuws-{datum}</id>",
            f"<title>{html.escape(titel, quote=False)}</title>",
            f"<published>{tijdstip}</published>",
            f"<updated>{tijdstip}</updated>",
            f'<content type="html">{html.escape(tekst, quote=False)}</content>',
            "</entry>",
        ]
    regels.append("</feed>")
    BESTAND.write_text("\n".join(regels) + "\n", encoding="utf-8")


def controleer():
    root = ET.parse(BESTAND).getroot()
    if root.tag != f"{{{ATOM}}}feed":
        fout("geen Atom-feed")
    entries = root.findall(f"{{{ATOM}}}entry")
    if not 1 <= len(entries) <= BEWAAR:
        fout(f"{len(entries)} berichten, verwacht 1 tot {BEWAAR}")
    ids = [e.findtext(f"{{{ATOM}}}id", "") for e in entries]
    if len(set(ids)) != len(ids):
        fout("dubbele berichten")
    for entry, ident in zip(entries, ids):
        if not re.fullmatch(r"wielernieuws-\d{4}-\d{2}-\d{2}(-proef|-\d+)?", ident):
            fout(f"onverwacht id {ident}")
        if entry.find(f"{{{ATOM}}}link") is not None:
            fout(f"{ident} heeft een link")
        datetime.datetime.fromisoformat(entry.findtext(f"{{{ATOM}}}published", ""))
        if not entry.findtext(f"{{{ATOM}}}content", "").startswith("<p>"):
            fout(f"{ident} heeft geen tekst")
    print(f"OK: {len(entries)} bericht(en), nieuwste {ids[0]}")


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "add":
        bericht = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))
        try:
            dag = datetime.date.fromisoformat(bericht.get("datum", ""))
            uur = datetime.time.fromisoformat(bericht.get("tijd", ""))
        except (TypeError, ValueError):
            fout("datum (jjjj-mm-dd) of tijd (uu:mm) klopt niet")
        tijdstip = datetime.datetime.combine(dag, uur, TZ).isoformat(timespec="seconds")
        titel = f"{DAGEN[dag.weekday()].capitalize()} {dag.day} {MAANDEN[dag.month - 1]}"
        berichten = lees()
        sleutel, volgnummer = dag.isoformat(), 1
        while sleutel in berichten:
            volgnummer += 1
            sleutel = f"{dag.isoformat()}-{volgnummer}"
        if volgnummer > 1:
            titel += ", aanvulling"
        eerder = "".join(tekst for _, _, tekst in berichten.values())
        berichten[sleutel] = (tijdstip, titel, inhoud(bericht, eerder))
        schrijf(berichten)
        controleer()
    elif sys.argv[1:] == ["check"]:
        controleer()
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
