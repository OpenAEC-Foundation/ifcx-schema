#!/usr/bin/env python3
"""Voegt upstream/ en parts/ samen tot het OpenAEC-superschema.

  python scripts/harmonize.py                      schrijft schemas/openaec.ifcx + schemas/HARMONISATIE.md
  python scripts/harmonize.py --controle           schrijft niets, meldt alleen
  python scripts/harmonize.py --versie 2026.52.0   schrijft de releasebestanden naar dist/

Afsluitcode 1 bij een conflict of een fout in een bestand. Bij een conflict
wordt er geen superschema geschreven, wel het rapport.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RELEASE_URL = "https://github.com/OpenAEC-Foundation/ifcx-schema/releases/download/v{}/openaec.ifcx"


def lees(pad):
    def geen_dubbele(paren):
        d = {}
        for k, v in paren:
            if k in d:
                raise ValueError(f"sleutel '{k}' staat er dubbel in")
            d[k] = v
        return d

    return json.loads(pad.read_text(encoding="utf-8"), object_pairs_hook=geen_dubbele)


def schrijf(pad, doc):
    pad.parent.mkdir(parents=True, exist_ok=True)
    pad.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--controle", action="store_true", help="niets schrijven, alleen melden")
    ap.add_argument("--versie", help="releaseversie jaar.week.patch; schrijft naar dist/")
    args = ap.parse_args()
    if args.versie and not re.fullmatch(r"\d{4}\.\d{1,2}\.\d+", args.versie):
        ap.error("versie moet jaar.week.patch zijn, bijvoorbeeld 2026.52.0")

    fouten, tellingen, tijden = [], [], []
    definities = {}  # naam -> [(bron, definitie)]
    bronnen = sorted((ROOT / "upstream").glob("*.ifcx")) + sorted((ROOT / "parts").glob("*.ifcx"))
    for pad in bronnen:
        naam = pad.relative_to(ROOT).as_posix()
        try:
            doc = lees(pad)
            schemas = doc["schemas"]
            tijden.append(doc["header"]["timestamp"][:10])
            items = list(schemas.items())
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            fouten.append(f"`{naam}`: niet te lezen ({type(e).__name__}: {e})")
            continue
        tellingen.append((naam, len(items)))
        for sleutel, definitie in items:
            definities.setdefault(sleutel, []).append((naam, definitie))

    conflicten, gedeeld = [], []
    for sleutel, lijst in sorted(definities.items()):
        if len(lijst) > 1:
            zelfde = all(d == lijst[0][1] for _, d in lijst)
            (gedeeld if zelfde else conflicten).append((sleutel, [b for b, _ in lijst]))

    voorbeelden = sorted((ROOT / "examples").glob("*.ifcx"))
    for pad in voorbeelden:
        naam = pad.relative_to(ROOT).as_posix()
        try:
            doc = lees(pad)
            gebruikt = {k for n in doc["data"] for k in (n.get("attributes") or {})}
            eigen = set(doc.get("schemas") or {})
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            fouten.append(f"`{naam}`: niet te lezen ({type(e).__name__}: {e})")
            continue
        for sleutel in sorted(gebruikt - eigen - set(definities)):
            fouten.append(f"`{naam}`: `{sleutel}` bestaat niet in het schema")

    r = ["# Harmonisatie", "", "Gemaakt door `scripts/harmonize.py`; niet met de hand aanpassen.", "",
         "| Bron | Definities |", "| --- | --- |"]
    r += [f"| `{n}` | {a} |" for n, a in tellingen]
    r += [f"| **Superschema** | **{len(definities)}** |", "", f"## Conflicten ({len(conflicten)})", ""]
    r += [f"- `{s}`: verschillend in {', '.join(f'`{b}`' for b in bs)}" for s, bs in conflicten] or ["Geen."]
    r += ["", f"## Fouten ({len(fouten)})", ""]
    r += [f"- {f}" for f in fouten] or ["Geen."]
    r += ["", f"## Gelijk in meerdere delen ({len(gedeeld)})", ""]
    r += [f"- `{s}`: {', '.join(f'`{b}`' for b in bs)}" for s, bs in gedeeld] or ["Geen."]
    rapport = "\n".join(r) + "\n"
    sys.stdout.reconfigure(encoding="utf-8")
    print(rapport)

    mis = bool(conflicten or fouten)
    if not args.controle and not args.versie:
        (ROOT / "schemas").mkdir(exist_ok=True)
        (ROOT / "schemas/HARMONISATIE.md").write_text(rapport, encoding="utf-8", newline="\n")
    if mis or args.controle:
        return int(mis)

    versie = args.versie or "ontwikkeling"
    superschema = {
        "header": {
            "id": RELEASE_URL.format(args.versie) if args.versie else "urn:openaec:schema:ontwikkeling",
            "ifcxVersion": "ifcx_alpha",
            "dataVersion": versie,
            "author": "OpenAEC Foundation",
            "timestamp": max(tijden) + "T00:00:00Z",
            "openaecSchema": versie,
        },
        "imports": [],
        "schemas": {s: lijst[0][1] for s, lijst in sorted(definities.items())},
        "data": [],
    }
    if not args.versie:
        schrijf(ROOT / "schemas/openaec.ifcx", superschema)
        return 0
    schrijf(ROOT / "dist/openaec.ifcx", superschema)
    voorbeeld = lees(ROOT / "examples/voorbeeld.ifcx")
    voorbeeld["header"]["openaecSchema"] = args.versie
    voorbeeld["imports"] = [{"uri": RELEASE_URL.format(args.versie)}]
    schrijf(ROOT / "dist/voorbeeld.ifcx", voorbeeld)
    return 0


if __name__ == "__main__":
    sys.exit(main())
