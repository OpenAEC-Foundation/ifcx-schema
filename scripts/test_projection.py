"""Contractproeven voor Open BIM Drawing #33 en IFCCAD #47, zonder CAD-engine."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from harmonize import ROOT, lees, schrijf
from projection import BLOCK_VIEW, DEFINITIONS, SOURCE, VIEW, compose, inspect_projection

PROJECT = "44afe2ad-6176-519c-8533-d5266b2f6b68"
STOREY = "038edea2-eb09-5844-b76c-f92f43c9ff30"
WALL = "4ef5bff8-6b26-556d-83b2-d25cdb1cab32"
COLUMN = "94389949-e8a0-514b-a746-573f1f7d986e"
PLAN = "26d1afd9-e640-53e8-8b83-78dc70fe0a96"
DRAWING = "b771b2de-8d6e-5c64-8e7a-0c5e30c5c030"
LAYOUT = "a5be95ed-311b-57ba-b4f7-e5df9677ebc5"
CUT = "2fe347ff-6d30-527f-b1e1-6ed192e9cf28"
SEEN = "4214b75a-2b69-55eb-ae53-b02c61c12116"
KEYS = ["7d779724-bfbf-5d1a-9f27-0ffa357fb6f9", "f3015d50-0c56-5c81-8098-12346f376375"]
BLOCK = "e623b7fd-7b67-8a8b-8389-ccff00000010"
SECTION, ELEVATION, EDGE, BEHIND, FACADE = [
    f"5b0023da-d63e-4e60-82e5-bc92c50431{n:02}" for n in range(4, 9)
]
ORDER = "ifccad::drawOrder"
LINE = "ifccad::geom::lineSegment"


def example(name="projectie"):
    return lees(ROOT / "examples" / (name + ".ifcx"))


def reopen(*layers):
    with TemporaryDirectory() as tmp:
        files = []
        for i, layer in enumerate(layers):
            path = Path(tmp) / f"heropend-{i}.ifcx"
            schrijf(path, layer)
            files.append(lees(path))
        return files


def vertical_coordinates(view, point):
    """Lees een opgeslagen vlak volgens de assenafspraak van ViewFrame::vertical."""
    x, y, z = [p - o for p, o in zip(point, view["originM"])]
    a, b = view["rightXY"]
    return a * x + b * y, z, -b * x + a * y


class ProjectionTests(unittest.TestCase):
    def test_reference_types_and_units(self):
        def fields(key):
            return DEFINITIONS[key]["value"]["objectRestrictions"]["values"]

        for field in ("source", "storey"):
            self.assertEqual(fields(VIEW)[field]["dataType"], "Reference")
        for field in ("cutOffsetM", "depthM"):
            self.assertEqual(fields(VIEW)[field]["quantityKind"], "Length")
        origin = fields(VIEW)["originM"]["arrayRestrictions"]
        self.assertEqual(origin["value"]["quantityKind"], "Length")
        self.assertNotIn("quantityKind", fields(VIEW)["rightXY"]["arrayRestrictions"]["value"])
        self.assertEqual(DEFINITIONS[BLOCK_VIEW]["value"]["dataType"], "Reference")
        self.assertEqual(fields(SOURCE)["view"]["dataType"], "Reference")
        array = fields(SOURCE)["elements"]["arrayRestrictions"]
        self.assertEqual(array["value"]["dataType"], "Reference")
        self.assertEqual(array["min"], 1)

    def check_plan(self, nodes, owner):
        lines, missing = inspect_projection(nodes)
        self.assertFalse(missing)
        self.assertEqual(lines, {WALL: {CUT, SEEN}, COLUMN: {CUT}})
        view = nodes[PLAN]["attributes"][VIEW]
        self.assertEqual((view["source"], view["storey"]), (PROJECT, STOREY))
        self.assertEqual((view["kind"], view["direction"]), ("downwardPlan", "negativeZ"))
        self.assertEqual((view["cutOffsetM"], view["depthM"]), (1.2, 1.3))
        self.assertEqual(view["sourceRevision"], "r1")
        self.assertEqual(view["generator"], "Open BIM Drawing")
        self.assertEqual(view["generatorVersion"], "841851f55")
        self.assertEqual(nodes[DRAWING]["attributes"]["ifccad::drawing"]["lengthUnit"], "mm")
        self.assertEqual(nodes[owner]["attributes"][ORDER], KEYS)
        self.assertEqual(nodes[owner]["children"], dict(zip(KEYS, [CUT, SEEN])))
        for path, role, elements, end in [(CUT, "Cut", [WALL, COLUMN], 200),
                                          (SEEN, "Projected", [WALL], 1800)]:
            attrs = nodes[path]["attributes"]
            self.assertEqual(attrs[SOURCE], {"view": PLAN, "role": role, "elements": elements})
            self.assertEqual(attrs[LINE]["end"], [end, 0])

    def test_inline_and_layers(self):
        inline = example()
        layers = [example("projectie-" + name) for name in ("model", "lijnen", "laag")]
        for inputs in ([inline], layers):
            saved = reopen(*inputs)
            self.assertEqual(inputs, saved)
            nodes = compose(*saved)
            self.assertEqual(nodes, compose(inline))
            self.check_plan(nodes, LAYOUT)
        self.assertNotIn(SOURCE, compose(layers[1])[CUT]["attributes"])
        self.assertNotIn(LINE, compose(layers[2])[CUT]["attributes"])

    def test_block_instances_and_empty_definition(self):
        layers = [example("projectie-" + name) for name in ("model", "blok", "laag")]
        saved = reopen(*layers)
        self.assertEqual(saved, layers)
        nodes = compose(*saved)
        self.check_plan(nodes, BLOCK)
        layout = nodes[LAYOUT]
        self.assertEqual(layout["attributes"][ORDER], [
            "e623b7fd-7b67-8a8b-8389-ccff00000013", "e623b7fd-7b67-8a8b-8389-ccff00000012"])
        instances = [nodes[layout["children"][key]] for key in layout["attributes"][ORDER]]
        self.assertEqual(len(instances), 2)
        self.assertNotEqual(instances[0]["path"], instances[1]["path"])
        for instance in instances:
            self.assertEqual(instance["inherits"]["block"], BLOCK)
            self.assertNotIn(SOURCE, instance["attributes"])
            self.assertNotIn(VIEW, instance["attributes"])
        transforms = [i["attributes"]["usd::xformop"]["transform"] for i in instances]
        self.assertEqual(transforms[0][3], [5000, 1000, 0, 1])
        self.assertEqual(transforms[0][0], [0, 2, 0, 0])
        self.assertEqual(transforms[1][3], [1000, 500, 0, 1])
        block = nodes[BLOCK]
        self.assertEqual(block["attributes"][BLOCK_VIEW], PLAN)
        block["children"].clear()
        block["attributes"][ORDER] = []
        del nodes[CUT], nodes[SEEN]
        empty = compose(*reopen({"data": list(nodes.values())}))
        self.assertEqual(inspect_projection(empty), ({}, set()))
        self.assertEqual(empty[BLOCK]["attributes"][BLOCK_VIEW], PLAN)

    def test_selection_per_placement(self):
        nodes = compose(*(example("projectie-" + name) for name in ("model", "blok", "laag")))
        lines, _ = inspect_projection(nodes)
        layout = nodes[LAYOUT]

        def occurrences(element):
            hits = []
            for key in layout["attributes"][ORDER]:
                instance = nodes[layout["children"][key]]
                block = nodes[instance["inherits"]["block"]]
                for child in block["attributes"][ORDER]:
                    if block["children"][child] in lines[element]:
                        hits.append((instance["path"], child))
            return hits

        first = "e623b7fd-7b67-8a8b-8389-ccff00000015"
        second = "e623b7fd-7b67-8a8b-8389-ccff00000014"
        self.assertEqual(occurrences(WALL), [(first, KEYS[0]), (first, KEYS[1]),
                                             (second, KEYS[0]), (second, KEYS[1])])
        self.assertEqual(occurrences(COLUMN), [(first, KEYS[0]), (second, KEYS[0])])

    def test_block_inline_and_offline(self):
        model, cad, links = [example("projectie-" + name) for name in ("model", "blok", "laag")]
        offline = compose(cad, links)
        self.assertEqual(inspect_projection(offline)[1], {PROJECT, STOREY, WALL, COLUMN})
        inline = dict(cad, data=list(offline.values()))
        saved = reopen(inline, model)
        self.assertEqual(compose(*saved), compose(model, cad, links))
        self.check_plan(compose(*saved), BLOCK)
        del offline[BLOCK]["attributes"][BLOCK_VIEW]
        with self.assertRaises(ValueError):
            inspect_projection(offline)

    def test_vertical_views_after_reopen(self):
        cad, model = example("projectie-verticaal"), example("projectie-model")
        self.assertEqual(inspect_projection(compose(cad))[1], {PROJECT, WALL, COLUMN})
        saved = reopen(cad, model)
        self.assertEqual(saved, [cad, model])
        nodes = compose(*saved)
        self.assertEqual(inspect_projection(nodes),
                         ({WALL: {EDGE, BEHIND, FACADE}, COLUMN: {EDGE}}, set()))
        for line, target, role in [(EDGE, SECTION, "Cut"), (BEHIND, SECTION, "Projected"),
                                   (FACADE, ELEVATION, "Projected")]:
            link = nodes[line]["attributes"][SOURCE]
            self.assertEqual((link["view"], link["role"]), (target, role))
        section = nodes[SECTION]["attributes"][VIEW]
        elevation = nodes[ELEVATION]["attributes"][VIEW]
        self.assertEqual((section["kind"], section["depthM"]), ("section", 3))
        self.assertEqual((elevation["kind"], elevation["depthM"]), ("elevation", 12))

        # Controlepunten in projectmeters, lijnbegin in mm en diepte in meters.
        def check(view, point, line, expected_depth):
            u, v, depth = vertical_coordinates(view, point)
            x, y = nodes[line]["attributes"][LINE]["start"]
            self.assertAlmostEqual(u * 1000, x)
            self.assertAlmostEqual(v * 1000, y)
            self.assertAlmostEqual(depth, expected_depth)

        check(section, [11.2, 21.6, 1.5], EDGE, 0)
        check(section, [8.8, 23.4, 1.5], BEHIND, 3)
        check(elevation, [10, 20, 1], FACADE, 10)

    def test_reversed_section_and_projected_only_section(self):
        cad = example("projectie-verticaal")
        view = next(n for n in cad["data"] if n["path"] == SECTION)["attributes"][VIEW]
        view["rightXY"] = [-0.6, -0.8]
        nodes = compose(*reopen(cad))
        inspect_projection(nodes)
        section = nodes[SECTION]["attributes"][VIEW]
        self.assertEqual(section["originM"], [10, 20, 1])
        self.assertEqual(section["rightXY"], [-0.6, -0.8])
        u, v, depth = vertical_coordinates(section, [8.8, 23.4, 1.5])
        self.assertAlmostEqual(u, -2)
        self.assertAlmostEqual(v, 0.5)
        self.assertAlmostEqual(depth, -3)
        self.assertEqual(nodes[ELEVATION]["attributes"][VIEW]["rightXY"], [-1, 0])
        # Een doorsnede met alleen zichtlijnen blijft een doorsnede.
        section["output"] = "projected-only"
        nodes[EDGE]["attributes"][SOURCE]["role"] = "Projected"
        inspect_projection(nodes)
        self.assertEqual(section["kind"], "section")

    def test_invalid_vertical_combinations(self):
        for path, key, value in [
            (SECTION, "direction", "negativeZ"), (SECTION, "cutOffsetM", 0),
            (SECTION, "originM", [0, 0]), (SECTION, "originM", [0, 0, float("inf")]),
            (SECTION, "rightXY", [1]), (SECTION, "rightXY", [1, 0, 0]),
            (SECTION, "rightXY", [0, 0]), (SECTION, "rightXY", [1, 1]),
            (SECTION, "rightXY", [float("nan"), 0]), (SECTION, "depthM", 0),
            (ELEVATION, "output", "cut-and-projected"), (ELEVATION, "output", "cut-only"),
            (ELEVATION, "kind", "vertical"), (SECTION, "output", "projected-only"),
        ]:
            with self.subTest(path=path, key=key, value=value):
                nodes = compose(example("projectie-verticaal"))
                nodes[path]["attributes"][VIEW][key] = value
                with self.assertRaises(ValueError):
                    inspect_projection(nodes)
        for field in ("originM", "rightXY"):
            nodes = compose(example("projectie-verticaal"))
            plan = compose(example())
            plan[PLAN]["attributes"][VIEW][field] = nodes[SECTION]["attributes"][VIEW].pop(field)
            with self.assertRaises(ValueError):
                inspect_projection(plan)
            with self.assertRaises(ValueError):
                inspect_projection(nodes)
        nodes = compose(example("projectie-verticaal"))
        nodes[FACADE]["attributes"][SOURCE]["role"] = "Cut"
        with self.assertRaises(ValueError):
            inspect_projection(nodes)

    def test_wrong_order_and_unknown_view(self):
        nodes = compose(example())
        nodes[LAYOUT]["attributes"][ORDER] = [KEYS[0], KEYS[0]]
        with self.assertRaises(ValueError):
            inspect_projection(nodes)
        nodes = compose(example())
        del nodes[PLAN]
        with self.assertRaises(ValueError):
            inspect_projection(nodes)

    def test_offline_edit_and_reattach(self):
        cad, links = example("projectie-lijnen"), example("projectie-laag")
        offline = compose(cad, links)
        self.assertEqual(inspect_projection(offline)[1], {PROJECT, STOREY, WALL, COLUMN})
        line = next(node for node in cad["data"] if node["path"] == CUT)
        line["attributes"][LINE]["start"] = [37, 0]
        other_file = example("projectie-model")
        other_file["header"]["id"] = "urn:openaec:voorbeeld:kopie"
        layers = reopen(cad, links, other_file)
        self.assertEqual(inspect_projection(compose(*layers[:2]))[1],
                         {PROJECT, STOREY, WALL, COLUMN})
        connected = compose(*layers)
        self.check_plan(connected, LAYOUT)
        self.assertEqual(connected[CUT]["attributes"][LINE]["start"], [37, 0])
        self.assertEqual(connected[CUT]["attributes"][SOURCE], offline[CUT]["attributes"][SOURCE])

    def test_invalid_links_and_settings(self):
        for path, field, value in [
            (CUT, "elements", []), (CUT, "elements", [WALL, WALL]),
            (CUT, "elements", [PROJECT]), (CUT, "elements", [STOREY]), (CUT, "elements", [LAYOUT]),
            (CUT, "elements", ["#42"]), (CUT, "view", WALL),
            (SEEN, "role", "Hidden"), (PLAN, "source", WALL), (PLAN, "storey", COLUMN),
            (PLAN, "depthM", 0), (PLAN, "depthM", -1), (PLAN, "depthM", True),
            (PLAN, "cutOffsetM", float("inf")), (PLAN, "direction", "positiveZ"),
            (PLAN, "output", "cut-only"), (PLAN, "output", "projected-only"),
        ]:
            with self.subTest(path=path, field=field, value=value):
                nodes = compose(example())
                nodes[path]["attributes"][VIEW if path == PLAN else SOURCE][field] = value
                with self.assertRaises(ValueError):
                    inspect_projection(nodes)

    def test_required_fields_and_single_role(self):
        for path, key, fields in [(PLAN, VIEW, ("source", "kind", "direction", "output",
                                                "depthM", "cutOffsetM")),
                                  (CUT, SOURCE, ("role", "view", "elements"))]:
            for field in fields:
                with self.subTest(field=field):
                    nodes = compose(example())
                    del nodes[path]["attributes"][key][field]
                    with self.assertRaises(ValueError):
                        inspect_projection(nodes)
        for output, excluded in [("cut-only", SEEN), ("projected-only", CUT)]:
            nodes = compose(example())
            view = nodes[PLAN]["attributes"][VIEW]
            for field in ("storey", "generator", "generatorVersion", "sourceRevision"):
                del view[field]
            view.update(output=output, cutOffsetM=-0.1)
            del nodes[excluded]["attributes"][SOURCE]
            self.assertEqual(inspect_projection(nodes)[0][WALL], {CUT, SEEN} - {excluded})

    def test_wrong_owner_and_conflicting_view(self):
        for target in (LAYOUT, WALL):
            nodes = compose(example())
            nodes[target]["attributes"][SOURCE] = nodes[CUT]["attributes"][SOURCE]
            with self.assertRaises(ValueError):
                inspect_projection(nodes)
        nodes = compose(example())
        nodes[CUT]["attributes"][BLOCK_VIEW] = PLAN
        with self.assertRaises(ValueError):
            inspect_projection(nodes)
        nodes = compose(example("projectie-blok"), example("projectie-laag"))
        nodes[BLOCK]["attributes"][BLOCK_VIEW] = LAYOUT
        with self.assertRaises(ValueError):
            inspect_projection(nodes)
        second = "e623b7fd-7b67-8a8b-8389-ccff000000ab"
        nodes[second] = dict(nodes[PLAN], path=second)
        nodes[BLOCK]["attributes"][BLOCK_VIEW] = second
        with self.assertRaises(ValueError):
            inspect_projection(nodes)


if __name__ == "__main__":
    unittest.main()
