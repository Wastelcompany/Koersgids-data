#!/usr/bin/env python3
"""Controleert koersgids.json: schema, datums, statussen en unieke ids. Exit 1 bij een fout."""
import json, re, sys, datetime

SERVICES = {"sporza", "vtm", "joyn", "nos", "hbo", "ard", "rtl", "rtbf", "ftv"}
STATUS = {"vast", "verwacht", "check"}
DISC = {"weg", "veld"}
GENDER = {"m", "v", "mv"}
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
AT = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$")


def d(s):
    return datetime.date.fromisoformat(s)


def check(doc):
    errs = []
    if doc.get("schema") != 1:
        errs.append("schema moet 1 zijn")
    if not DATE.match(str(doc.get("updated", ""))):
        errs.append("updated mist of is geen datum")
    races = doc.get("races")
    if not isinstance(races, list) or not races:
        return errs + ["races mist of is leeg"]
    seen = set()
    for i, r in enumerate(races):
        p = f"races[{i}] {r.get('id', '?')}"
        for k in ("id", "name", "start", "end", "disc", "cat", "gender", "loc", "where"):
            if k not in r:
                errs.append(f"{p}: veld {k} ontbreekt")
        if errs and errs[-1].startswith(p):
            continue
        if r["id"] in seen:
            errs.append(f"{p}: dubbele id")
        seen.add(r["id"])
        if not re.match(r"^[a-z0-9-]+$", r["id"]):
            errs.append(f"{p}: id mag alleen a-z, 0-9 en -")
        if r["disc"] not in DISC:
            errs.append(f"{p}: disc {r['disc']}")
        if r["gender"] not in GENDER:
            errs.append(f"{p}: gender {r['gender']}")
        for k in ("start", "end"):
            if not DATE.match(r[k]):
                errs.append(f"{p}: {k} is geen datum")
        if DATE.match(r["start"]) and DATE.match(r["end"]) and d(r["end"]) < d(r["start"]):
            errs.append(f"{p}: einde voor start")
        if not r["where"]:
            errs.append(f"{p}: where is leeg")
        for w in r["where"]:
            if w.get("svc") not in SERVICES:
                errs.append(f"{p}: onbekende zender {w.get('svc')}")
            if w.get("st") not in STATUS:
                errs.append(f"{p}: onbekende status {w.get('st')}")
            if "chk" in w and not DATE.match(w["chk"]):
                errs.append(f"{p}: chk is geen datum")
        for s in r.get("starts", []):
            if not AT.match(s.get("at", "")):
                errs.append(f"{p}: starts.at moet JJJJ-MM-DDTUU:MM zijn")
            elif not (r["start"] <= s["at"][:10] <= r["end"]):
                errs.append(f"{p}: start valt buiten de koers")
    for r in races:
        for day in r.get("rest", []):
            if not DATE.match(str(day)) or not (r.get("start", "") <= day <= r.get("end", "")):
                errs.append(f"{r.get('id', '?')}: rustdag {day} valt niet binnen de koers")
    ordered = [r["start"] for r in races]
    if ordered != sorted(ordered):
        errs.append("races staan niet op volgorde van startdatum")
    return errs


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "koersgids.json"
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    errs = check(doc)
    for e in errs:
        print("FOUT:", e)
    if errs:
        sys.exit(1)
    print(f"OK: {len(doc['races'])} koersen, bijgewerkt {doc['updated']}")
