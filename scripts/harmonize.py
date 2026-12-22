#!/usr/bin/env python3
"""Voegt upstream/ en parts/ samen tot het OpenAEC-superschema.

  python scripts/harmonize.py                      schrijft schemas/openaec.ifcx + schemas/HARMONISATIE.md
  python scripts/harmonize.py --controle           schrijft niets, meldt alleen
  python scripts/harmonize.py --versie 2026.52.0   schrijft de releasebestanden naar dist/

Controleert ook of elke definitie de taal van IFCX volgt en of de waarden in
examples/ bij het schema passen. Afsluitcode 1 bij een conflict of een fout in
een bestand. Dan wordt er geen superschema geschreven, wel het rapport.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RELEASE_URL = "https://github.com/OpenAEC-Foundation/ifcx-schema/releases/download/v{}/openaec.ifcx"

# De typen en grootheden van IFCX: schema/ifcx.tsp en schema/ifcx-quantity-kinds.tsp
# in github.com/buildingSMART/IFC5-development.
TYPEN = {
    "Real": lambda w: isinstance(w, (int, float)) and not isinstance(w, bool),
    "Integer": lambda w: isinstance(w, int) and not isinstance(w, bool),
    "Boolean": lambda w: isinstance(w, bool),
    "Array": lambda w: isinstance(w, list),
    "Object": lambda w: isinstance(w, dict),
    **dict.fromkeys(("String", "DateTime", "Enum", "Reference", "Blob"), lambda w: isinstance(w, str)),
}
GROOTHEDEN = {
    "Plane angle", "Thermodynamic temperature", "Electric current", "Time", "Frequency", "Mass", "Length",
    "Linear velocity", "Force", "Pressure", "Area", "Energy", "Power", "Volume",
}
# Namen van buitenaf horen in upstream/. Wat daar nog ontbreekt, staat op een plek.
VAN_BUITEN = ("bsi::", "usd::")
AANVULLING = "parts/ifc.ifcx"


def definitiefouten(d, plek):
    """Wat er niet klopt aan een definitie, als lijst van meldingen."""
    if not isinstance(d, dict) or d.get("dataType") not in TYPEN:
        return [f"{plek}: onbekend dataType"]
    fouten = []
    if "quantityKind" in d and d["quantityKind"] not in GROOTHEDEN:
        fouten.append(f"{plek}: onbekende quantityKind '{d['quantityKind']}'")
    if d["dataType"] == "Enum" and not d.get("enumRestrictions", {}).get("options"):
        fouten.append(f"{plek}: keuzelijst zonder opties")
    if "arrayRestrictions" in d:
        fouten += definitiefouten(d["arrayRestrictions"].get("value"), plek + "[]")
    for veld, sub in d.get("objectRestrictions", {}).get("values", {}).items():
        fouten += definitiefouten(sub, f"{plek}.{veld}")
    return fouten


def waardefouten(w, d, plek):
    """Wat er niet klopt aan een waarde volgens haar definitie. Extra velden mogen."""
    if not TYPEN[d["dataType"]](w):
        return [f"{plek}: geen {d['dataType']}"]
    fouten = []
    if d["dataType"] == "Enum" and w not in d["enumRestrictions"]["options"]:
        fouten.append(f"{plek}: '{w}' staat niet in de keuzelijst")
    if d["dataType"] == "Array" and "arrayRestrictions" in d:
        r = d["arrayRestrictions"]
        if not r.get("min", 0) <= len(w) <= r.get("max", len(w)):
            fouten.append(f"{plek}: {len(w)} waarden, dat mag niet")
        for i, sub in enumerate(w):
            fouten += waardefouten(sub, r["value"], f"{plek}[{i}]")
    if d["dataType"] == "Object":
        for veld, sub in d.get("objectRestrictions", {}).get("values", {}).items():
            if veld in w:
                fouten += waardefouten(w[veld], sub, f"{plek}.{veld}")
            elif not sub.get("optional"):
                fouten.append(f"{plek}.{veld}: ontbreekt")
    return fouten


def lees(pad):
    def geen_dubbele(paren):
        d = {}
        for k, v in paren:
            if k in d:
                raise ValueError(f"sleutel '{k}' staat er dubbel in")
            d[k] = v
        return d

    return json.loads(pad.read_text(encoding="utf-8"), object_pairs_hook=geen_dubbele)


def schrijf(pad, doc, compact=False):
    pad.parent.mkdir(parents=True, exist_ok=True)
    opmaak = {"separators": (",", ":")} if compact else {"indent": 2}
    pad.write_text(json.dumps(doc, ensure_ascii=False, **opmaak) + "\n", encoding="utf-8", newline="\n")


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
            waarde = definitie.get("value") if isinstance(definitie, dict) else None
            fouten += [f"`{naam}`: {f}" for f in definitiefouten(waarde, sleutel)]
            if sleutel.startswith(VAN_BUITEN) and not naam.startswith("upstream/") and naam != AANVULLING:
                fouten.append(f"`{naam}`: `{sleutel}` hoort in `upstream/` of `{AANVULLING}`")

    conflicten, gedeeld = [], []
    for sleutel, lijst in sorted(definities.items()):
        if len(lijst) > 1:
            zelfde = all(d == lijst[0][1] for _, d in lijst)
            (gedeeld if zelfde else conflicten).append((sleutel, [b for b, _ in lijst]))

    voorbeelden = sorted((ROOT / "examples").glob("*.ifcx"))
    for pad in voorbeelden if not fouten else []:
        naam = pad.relative_to(ROOT).as_posix()
        try:
            doc = lees(pad)
            gebruikt = [(n["path"], k, w) for n in doc["data"] for k, w in (n.get("attributes") or {}).items()]
            eigen = doc.get("schemas") or {}
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            fouten.append(f"`{naam}`: niet te lezen ({type(e).__name__}: {e})")
            continue
        for sleutel in sorted({k for _, k, _ in gebruikt} - set(eigen) - set(definities)):
            fouten.append(f"`{naam}`: `{sleutel}` bestaat niet in het schema")
        for knoop, sleutel, w in gebruikt:
            if sleutel in definities and sleutel not in eigen:
                d = definities[sleutel][0][1]["value"]
                fouten += [f"`{naam}`: {f}" for f in waardefouten(w, d, f"{knoop} {sleutel}")]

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
    schrijf(ROOT / "dist/openaec.ifcx", superschema, compact=True)
    for naam in ("voorbeeld", "heiwerk", "ifccad-huis", "ifccad-blokattributen"):
        voorbeeld = lees(ROOT / f"examples/{naam}.ifcx")
        voorbeeld["imports"] = [{"uri": RELEASE_URL.format(args.versie)}]
        schrijf(ROOT / f"dist/{naam}.ifcx", voorbeeld)
    return 0


if __name__ == "__main__":
    sys.exit(main())
