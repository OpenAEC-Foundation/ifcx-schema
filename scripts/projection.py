"""Semantische controle voor de projectievoorbeelden, geen algemene IFCX-lezer."""
from copy import deepcopy
from math import hypot, isclose, isfinite
from uuid import UUID

from harmonize import ROOT, lees, waardefouten

VIEW = "openaec::projection::view"
SOURCE = "openaec::projection::source"
BLOCK_VIEW = "openaec::projection::blockView"
DEFINITIONS = lees(ROOT / "parts/open-bim-drawing.ifcx")["schemas"]
ORDER = "ifccad::drawOrder"


def uuid_path(value):
    if not isinstance(value, str) or str(UUID(value)) != value:
        raise ValueError(f"Ongeldig UUID-pad {value!r}")
    return value


def compose(*layers):
    """Voeg uitsluitend aanvullende attributen op dezelfde paden samen."""
    nodes = {}
    for layer in layers:
        for record in layer["data"]:
            path = uuid_path(record["path"])
            target = nodes.setdefault(path, {"path": path})
            for key, fields in record.items():
                if key == "path":
                    continue
                dest = target.setdefault(key, {})
                if dest.keys() & fields.keys():
                    raise ValueError(f"{path}: overlappende waarden in {key}")
                dest.update(deepcopy(fields))
    return nodes


def check_view(path, view):
    """Controleer de samenhang na validatie van de afzonderlijke IFCX-velden."""
    if not isfinite(view["depthM"]) or view["depthM"] <= 0:
        raise ValueError(f"{path}: ongeldige kijkdiepte")
    if view["kind"] == "downwardPlan":
        if view["direction"] != "negativeZ" or "originM" in view or "rightXY" in view:
            raise ValueError(f"{path}: ongeldig plattegrondvlak")
        if "cutOffsetM" not in view or not isfinite(view["cutOffsetM"]):
            raise ValueError(f"{path}: ontbrekende of ongeldige snijhoogte")
        return

    if view["direction"] != "horizontal" or "cutOffsetM" in view:
        raise ValueError(f"{path}: ongeldig verticaal vlak")
    if "originM" not in view or not all(map(isfinite, view["originM"])):
        raise ValueError(f"{path}: ontbrekende of ongeldige oorsprong")
    if "rightXY" not in view or not isclose(hypot(*view["rightXY"]), 1, rel_tol=0, abs_tol=1e-12):
        raise ValueError(f"{path}: rightXY moet een horizontale eenheidsvector zijn")
    if view["kind"] == "elevation" and view["output"] != "projected-only":
        raise ValueError(f"{path}: een gevel bevat alleen zichtlijnen")


def inspect_projection(nodes, product_classes=("IfcWall", "IfcColumn")):
    """Geef inkomende lijnen en onopgeloste modelpaden voor een samengestelde tekening.

    De voorbeeldmodellen kennen twee productklassen. Een consument bepaalt
    productlidmaatschap uit het toepasselijke IFC-schema.
    """
    incoming, missing = {}, set()

    def model_target(path, classes):
        if uuid_path(path) not in nodes:
            missing.add(path)
            return
        attrs = nodes[path].get("attributes", {})
        if attrs.get("bsi::ifc::class", {}).get("code") not in classes:
            raise ValueError(f"{path}: verkeerd IFC-doeltype")

    def view_target(path):
        attrs = nodes.get(uuid_path(path), {}).get("attributes", {})
        if VIEW not in attrs:
            raise ValueError(f"{path}: geen projectieaanzicht")
        return attrs[VIEW]

    # Eerst de vormen controleren, ook bij voorwaartse verwijzingen.
    for path, node in nodes.items():
        attrs = node.get("attributes", {})
        for key in attrs.keys() & DEFINITIONS.keys():
            errors = waardefouten(attrs[key], DEFINITIONS[key]["value"], f"{path} {key}")
            if errors:
                raise ValueError(", ".join(errors))

    for path, node in nodes.items():
        attrs = node.get("attributes", {})
        if VIEW in attrs:
            if "bsi::ifc::class" in attrs or any(k.startswith("ifccad::") for k in attrs):
                raise ValueError(f"{path}: een aanzicht heeft een zelfstandig pad")
            view = attrs[VIEW]
            model_target(view["source"], {"IfcProject"})
            if "storey" in view:
                model_target(view["storey"], {"IfcBuildingStorey"})
            check_view(path, view)

        if SOURCE in attrs:
            if "ifccad::geom::lineSegment" not in attrs:
                raise ValueError(f"{path}: geen gegenereerde lijn")
            source = attrs[SOURCE]
            view = view_target(source["view"])
            allowed = {"cut-only": {"Cut"}, "projected-only": {"Projected"},
                       "cut-and-projected": {"Cut", "Projected"}}
            if source["role"] not in allowed[view["output"]]:
                raise ValueError(f"{path}: rol past niet bij uitvoer")
            elements = source["elements"]
            if len(set(elements)) != len(elements):
                raise ValueError(f"{path}: dubbele bijdrage")
            for element in elements:
                model_target(element, product_classes)
                incoming.setdefault(element, set()).add(path)

        if BLOCK_VIEW in attrs:
            if "ifccad::blockDefinition" not in attrs:
                raise ValueError(f"{path}: geen blockdefinitie")
            view_target(attrs[BLOCK_VIEW])

        if "ifccad::layout" in attrs or "ifccad::blockDefinition" in attrs:
            children = node.get("children", {})
            if ORDER not in attrs or sorted(attrs[ORDER]) != sorted(children):
                raise ValueError(f"{path}: ongeldige tekenvolgorde")
            for key, child in children.items():
                uuid_path(key)
                if uuid_path(child) not in nodes:
                    raise ValueError(f"{path}: ontbrekend tekenobject {child}")
                member = nodes[child].get("attributes", {})
                if "ifccad::blockDefinition" in attrs and SOURCE in member:
                    if member[SOURCE]["view"] != attrs.get(BLOCK_VIEW):
                        raise ValueError(f"{path}: lijn en block moeten hetzelfde aanzicht noemen")
        if "block" in node.get("inherits", {}):
            target = nodes.get(uuid_path(node["inherits"]["block"]), {})
            if "ifccad::blockDefinition" not in target.get("attributes", {}):
                raise ValueError(f"{path}: ongeldige blockinstantie")

    return incoming, missing
