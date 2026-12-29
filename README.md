# IFCX-schema van OpenAEC

Hier beheren we de IFCX-definities voor OpenAEC. Het script
[`harmonize.py`](scripts/harmonize.py) voegt de definities uit [parts](parts/)
en [upstream](upstream/) samen in [`openaec.ifcx`](schemas/openaec.ifcx).

## IFCX binnen OpenAEC

| Repository | Verantwoordelijkheid |
| --- | --- |
| [ifcx](https://github.com/OpenAEC-Foundation/ifcx) | De [architectuur](https://github.com/OpenAEC-Foundation/ifcx/tree/main/architecture) en de Rust-bibliotheek `ifcx-core` voor lezen, schrijven en laagcompositie. |
| **ifcx-schema** (deze repository) | Gedeelde domeinbegrippen en applicatiespecifieke definities, samen uitgegeven als [`openaec.ifcx`](https://github.com/OpenAEC-Foundation/ifcx-schema/releases). |
| [ifcx-explorer](https://github.com/OpenAEC-Foundation/ifcx-explorer) | Het referentiegebouw, de viewer en de koppelingen met Studio’s waarmee we de afspraken in de praktijk toetsen. |

## Opbouw van het schema

| Map | Inhoud |
| --- | --- |
| [parts](parts/) | De gedeelde begrippen per domein, en per tool een bestand `<reponaam>.ifcx`. Hier schrijf je. |
| [schemas](schemas/) | Het superschema en het harmonisatierapport. Gegenereerd, niet met de hand aanpassen. |
| [upstream](upstream/) | De schema's van buitenaf waar we op bouwen: IFC en USD. |
| [examples](examples/) | `voorbeeld.ifcx` (wand, hoeveelheid en planning), `heiwerk.ifcx` (planning en begroting op hetzelfde werk), `bim-suite.ifcx` (wand, tekening, document en opmerking) en de [twee IFCCAD-tekeningen](parts/IFCCAD.md#voorbeelden). In `definities/` staan voorbeelden van [afwijkende definities en releases](parts/README.md#definities-in-een-bestand). |

De definities kunnen per week veranderen. In [WIJZIGINGEN.md](WIJZIGINGEN.md)
lees je wat er per release verandert en wat jouw tool daarvoor moet doen.

## Gedeeld of eigen

**Gedeelde begrippen** staan in een bestand per domein. Hoe je ze gebruikt, staat
in [parts/README.md](parts/README.md).

| Domein | Begrippen | Stemt wijzigingen af |
| --- | --- | --- |
| [common](parts/common.ifcx) | naam, categorie en rol van een object | alle tools |
| [ifc](parts/ifc.ifcx) | IFC-namen die in `upstream/` nog ontbreken, gegevens uit IFC4 | Open BIM Studio, Open Stair Studio |
| [material](parts/material.ifcx) | materiaal en laagopbouw | Open BIM Studio |
| [opening](parts/opening.ifcx) | sparing | Open BIM Studio, Open Frame Studio |
| [quantity](parts/quantity.ifcx) | hoeveelheid | Open Calc Studio, Open PDF Studio |
| [cost](parts/cost.ifcx) | begrotingspost | Open Calc Studio, Open PDF Studio |
| [planning](parts/planning.ifcx) | taak, relatie, kalender, resource | Open Planner Studio |
| [work](parts/work.ifcx) | werkzaamheid waar planning en begroting naar verwijzen | Open Planner Studio, Open Calc Studio |
| [foundation](parts/foundation.ifcx) | paal, belasting, sondering, draagkracht | Pile Plan Studio |
| [project](parts/project.ifcx) | projectgegevens | alle tools |
| [source](parts/source.ifcx) | bronbestand en ingesloten bestand | Open Office Studio, Pile Plan Studio, Open PDF Studio |
| [drawing](parts/drawing.ifcx) | tekenstandaard, pennen, lijnen, arceringen, tekeningsjabloon en huisstijl | Open BIM Suite |
| [projection](parts/Open-BIM-Drawing.md) | aanzichten en herkomst van gegenereerde CAD-lijnen | Open BIM Drawing, IFCCAD |
| [classification](parts/classification.ifcx) | NL-SfB en andere classificatie | Open BIM Suite |
| [document](parts/document.ifcx) | document met revisies, rapport | Open BIM Suite, Open Geotechniek Studio, Open PDF Studio |
| [issue](parts/issue.ifcx) | opmerking met reacties, zoals een onderwerp in BCF | Open BIM Suite, Open PDF Studio |

**Eigen gegevens** staan in `parts/<reponaam>.ifcx`: alles wat alleen die tool nodig
heeft om een project te heropenen, zoals weergave en instellingen.

`parts/ifcx-explorer.ifcx` is **experimenteel**. Bouw er niet op: een begrip dat een
tweede tool nodig heeft, verhuist naar een domein.

## Jouw deel wegschrijven

1. Kijk eerst in de domeinen en in `upstream/` of een begrip al bestaat en gebruik dat dan.
2. Zet eigen gegevens in `parts/<reponaam>.ifcx`, met de naam `openaec::<tool>::<begrip>`.
3. Is een begrip ook voor een andere tool bruikbaar? Zet het dan in een domein, met de
   naam `openaec::<domein>::<begrip>`.
4. Voeg aan een gedeeld begrip alleen optionele velden toe. Voor een andere wijziging
   stem je af met de tools uit de tabel, en je zet haar in `WIJZIGINGEN.md`.
5. Controleer met `python scripts/harmonize.py --controle` (Python 3, verder niets nodig).
6. Push rechtstreeks naar `main`. Een pull request is niet nodig.

Hetzelfde begrip met twee verschillende definities is een conflict. De controle
op GitHub wordt dan rood, en zolang het conflict er is komt er geen release. Dat
geldt ook voor een definitie die de taal van IFCX niet volgt en voor een voorbeeld
dat niet bij het schema past.

## Eenheden

- Een getal met `quantityKind` staat in de SI-eenheid: m, m², m³, N, rad.
- Een getal in een andere eenheid krijgt geen `quantityKind`. De eenheid staat dan in de
  naam, zoals `widthMm`, of in een veld ernaast, zoals `unit` bij een hoeveelheid.

## Ritme

- **Overdag** schrijven de tools hun deel weg.
- **Halverwege de dag** is de harmonisatie: conflicten oplossen,
  `python scripts/harmonize.py` draaien en het resultaat pushen.
- **Aan het eind van de dag** halen de tools het resultaat op.
- **Vrijdagmiddag** maakt GitHub de release, genummerd als jaar.week.patch,
  bijvoorbeeld `v2026.52.0`.

Een tool gebruikt de release van de **vorige week**, met een vast versienummer.
Zo verandert het schema niet terwijl je ermee bouwt.

## Schemaversie in het bestand

Elk IFCX-bestand dat een tool opslaat, legt de schemaversie vast in `imports`:

```json
{
  "header": {},
  "imports": [
    { "uri": "https://github.com/OpenAEC-Foundation/ifcx-schema/releases/download/v2026.52.0/openaec.ifcx" }
  ]
}
```

(De velden van `header` zijn hier weggelaten.)

- **Opslaan:** zet `imports` voor `data`. Een openvenster vindt de versie dan zonder het
  hele bestand te lezen.
- **Openen:** lees de versie uit de URI. Downloaden is niet nodig.
- **Oudere bestanden** hebben ook `header.openaecSchema`. Bewaar dat veld als het er staat
  en schrijf het niet in nieuwe bestanden. Wijkt het af, dan waarschuwt de tool en geldt
  `imports`. Staat de versie alleen in de header, gebruik die dan.

Elke tool toont welke schemaversie hij gebruikt, en in de details van het
openvenster de versie van het gekozen bestand.

In de twee IFCCAD-voorbeelden in de broncode verwijst `imports` naar het
ontwikkelschema van deze checkout. De weekrelease vervangt die verwijzing
door de URL van het bijbehorende `openaec.ifcx`. `bim-suite.ifcx` verwijst ook naar
het ontwikkelschema en zit niet in de release.

## Licentie

[MPL-2.0](LICENSE). De bestanden in `upstream/` zijn van buildingSMART en
OpenUSD en houden hun eigen licentie. Het CAD-schema en de
CAD-voorbeelden zijn gebaseerd op [IFCCAD](https://github.com/OpenAEC-Foundation/ifccad).
