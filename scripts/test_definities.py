"""De voorbeelden uit examples/definities, met per bestand de verwachte uitkomst."""
import unittest

from definities import AANGEVULD, GELIJK, GEWIJZIGD, OUDER, vergelijk, verenigbaar
from harmonize import RELEASE_URL, ROOT, definitiefouten, lees, waardefouten

MAP = ROOT / "examples/definities"
QUANTITY, ACTIVITY = "openaec::quantity", "openaec::planning::activity"
RELEASES = {RELEASE_URL.format(v): lees(MAP / f"releases/{v}.ifcx")["schemas"] for v in ("2026.52.0", "2026.52.1")}


def release(doc):
    (bron,) = doc["imports"]
    return RELEASES[bron["uri"]]


def waarden(doc, naam):
    return [n["attributes"][naam] for n in doc["data"] if naam in n["attributes"]]


def toets(doc, naam, schemas=None):
    """Hoe de lokale definitie verschilt, en de fouten in de waarden."""
    geldig = (schemas or release(doc))[naam]
    soort = GELIJK
    if naam in doc["schemas"]:
        geldig, soort = vergelijk(geldig, doc["schemas"][naam])
    return soort, [f for w in waarden(doc, naam) for f in waardefouten(w, geldig["value"], naam)]


class Definities(unittest.TestCase):
    def test_voorbeelden_volgen_de_taal(self):
        for pad in MAP.rglob("*.ifcx"):
            for naam, d in lees(pad)["schemas"].items():
                self.assertEqual(definitiefouten(d["value"], naam), [], pad.name)

    def test_oude_kopie(self):
        nieuw, oud = [s[QUANTITY] for s in reversed(RELEASES.values())]
        self.assertEqual(vergelijk(nieuw, nieuw), (nieuw, GELIJK))
        self.assertEqual(vergelijk(nieuw, oud), (nieuw, OUDER))

    def test_aangevuld_veld_telt_mee(self):
        doc = lees(MAP / "aangevuld.ifcx")
        self.assertEqual(toets(doc, QUANTITY), (AANGEVULD, []))
        geldig, _ = vergelijk(release(doc)[QUANTITY], doc["schemas"][QUANTITY])
        velden = geldig["value"]["objectRestrictions"]["values"]
        self.assertIn("margin", velden)
        self.assertIn("quantitySet", velden)  # ontbreekt lokaal, blijft uit de release
        fout = {**waarden(doc, QUANTITY)[0], "margin": "veel"}
        self.assertEqual(waardefouten(fout, geldig["value"], QUANTITY), [f"{QUANTITY}.margin: geen Real"])

    def test_gewijzigd_type_verliest_van_de_release(self):
        doc = lees(MAP / "gewijzigd.ifcx")
        self.assertEqual(toets(doc, QUANTITY), (GEWIJZIGD, [f"{QUANTITY}.value: geen Real"]))
        self.assertEqual(vergelijk(release(doc)[QUANTITY], doc["schemas"][QUANTITY])[0], release(doc)[QUANTITY])

    def test_elke_bron_houdt_haar_release(self):
        planning, begroting = lees(MAP / "planning.ifcx"), lees(MAP / "begroting.ifcx")
        self.assertNotEqual(planning["imports"], begroting["imports"])
        self.assertEqual(toets(planning, ACTIVITY), (GELIJK, []))
        self.assertEqual(toets(planning, QUANTITY), (GELIJK, []))
        self.assertEqual(toets(begroting, QUANTITY), (GELIJK, []))
        oud, nieuw = release(planning), release(begroting)
        self.assertTrue(verenigbaar(oud[QUANTITY], nieuw[QUANTITY]))
        self.assertFalse(verenigbaar(oud[ACTIVITY], nieuw[ACTIVITY]))
        # Zonder omzetting past de taak niet bij de release van de begroting.
        self.assertEqual(set(toets(planning, ACTIVITY, nieuw)[1]),
                         {f"{ACTIVITY}.name: ontbreekt", f"{ACTIVITY}.predefinedType: ontbreekt"})

    def test_andere_wijzigingen(self):
        def d(**velden):
            return {"value": {"dataType": "Object", "objectRestrictions": {"values": velden}}}
        lengte = {"dataType": "Real", "quantityKind": "Length"}
        keuze = {"dataType": "Enum", "enumRestrictions": {"options": ["A", "B"]}}
        rij = {"dataType": "Array", "arrayRestrictions": {"value": d(a=lengte)["value"]}}
        for naam, een, twee, soort in [
            ("eenheid", d(a=lengte), d(a={**lengte, "quantityKind": "Area"}), GEWIJZIGD),
            ("nieuw verplicht veld", d(a=lengte), d(a=lengte, b=lengte), GEWIJZIGD),
            ("verplicht veld weg", d(a=lengte), d(), GEWIJZIGD),
            ("niet meer verplicht", d(a=lengte), d(a={**lengte, "optional": True}), GEWIJZIGD),
            ("minder keuzes", d(a=keuze), d(a={**keuze, "enumRestrictions": {"options": ["A"]}}), OUDER),
            ("andere keuze", d(a=keuze), d(a={**keuze, "enumRestrictions": {"options": ["A", "C"]}}), GEWIJZIGD),
            ("veld in een rij", d(r=rij), d(r={**rij, "arrayRestrictions": {
                "value": d(a=lengte, b={**lengte, "optional": True})["value"]}}), AANGEVULD),
        ]:
            with self.subTest(naam):
                self.assertEqual(vergelijk(een, twee)[1], soort)
                self.assertEqual(verenigbaar(een, twee), soort != GEWIJZIGD)
                self.assertEqual(verenigbaar(twee, een), soort != GEWIJZIGD)


if __name__ == "__main__":
    unittest.main()
