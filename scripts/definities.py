"""Welke definitie geldt, volgens parts/README.md#definities-in-een-bestand.

Klein voorbeeld om het gedrag van een lezer tegen te toetsen. De verwachte
uitkomsten per voorbeeldbestand staan in test_definities.py.
"""
from copy import deepcopy

GELIJK, OUDER, AANGEVULD, GEWIJZIGD = "gelijk", "ouder", "aangevuld", "gewijzigd"


def _loop(basis, ander, uit):
    """Vult uit aan met wat ander extra heeft. Geeft de gevonden verschillen."""
    los = ("optional", "enumRestrictions", "arrayRestrictions", "objectRestrictions")
    if {k: v for k, v in basis.items() if k not in los} != {k: v for k, v in ander.items() if k not in los}:
        return {GEWIJZIGD}
    if bool(basis.get("optional")) != bool(ander.get("optional")):
        return {GEWIJZIGD}
    soorten = set()
    opties, andere = [set(d.get("enumRestrictions", {}).get("options", [])) for d in (basis, ander)]
    if andere - opties:
        soorten.add(GEWIJZIGD)
    elif opties - andere:
        soorten.add(OUDER)
    rij, andere_rij = basis.get("arrayRestrictions"), ander.get("arrayRestrictions")
    if rij and andere_rij and all(rij.get(k) == andere_rij.get(k) for k in ("min", "max")):
        soorten |= _loop(rij["value"], andere_rij["value"], uit["arrayRestrictions"]["value"])
    elif rij != andere_rij:
        soorten.add(GEWIJZIGD)
    velden, andere_velden = [d.get("objectRestrictions", {}).get("values", {}) for d in (basis, ander)]
    for naam in velden.keys() | andere_velden.keys():
        if naam in velden and naam in andere_velden:
            soorten |= _loop(velden[naam], andere_velden[naam], uit["objectRestrictions"]["values"][naam])
        elif not (velden.get(naam) or andere_velden[naam]).get("optional"):
            soorten.add(GEWIJZIGD)
        elif naam in velden:
            soorten.add(OUDER)
        else:
            soorten.add(AANGEVULD)
            uit.setdefault("objectRestrictions", {}).setdefault("values", {})[naam] = deepcopy(andere_velden[naam])
    return soorten


def vergelijk(release, lokaal):
    """De definitie die geldt, en hoe de lokale van de release verschilt."""
    geldig = deepcopy(release)
    soorten = _loop(release["value"], lokaal["value"], geldig["value"])
    if GEWIJZIGD in soorten:
        return deepcopy(release), GEWIJZIGD
    for soort in (AANGEVULD, OUDER):
        if soort in soorten:
            return geldig, soort
    return geldig, GELIJK


def verenigbaar(een, twee):
    """Of gegevens volgens twee releases zonder omzetting samen te gebruiken zijn."""
    # Beide kanten op: wie de ruimere keuzelijst heeft, maakt niet uit.
    return any(vergelijk(a, b)[1] != GEWIJZIGD for a, b in ((een, twee), (twee, een)))
