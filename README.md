# IFCX-schema van OpenAEC

Eén gedeeld IFCX-schema voor alle OpenAEC-tools. Elke tool schrijft zijn eigen
deel weg; samen vormen die delen het superschema `openaec.ifcx`. Elke vrijdag
komt daar een release van. Het schema is in ontwikkeling: definities kunnen per
week veranderen.

| Map | Inhoud |
| --- | --- |
| [parts](parts/) | Eén bestand per tool, `<reponaam>.ifcx`. Hier schrijf je. |
| [schemas](schemas/) | Het superschema en het harmonisatierapport. Gegenereerd, niet met de hand aanpassen. |
| [upstream](upstream/) | De schema's van buitenaf waar we op bouwen: IFC en USD. |
| [examples](examples/) | `voorbeeld.ifcx` (klein, met wand, hoeveelheid en planning) en `ifccad-huis.ifcx` (tekening). |

Het grote voorbeeldgebouw staat in de [IFCX Explorer](https://github.com/OpenAEC-Foundation/ifcx-explorer).

## Jouw deel wegschrijven

1. Zet de definities van je tool in `parts/<reponaam>.ifcx`. Pas alleen je eigen bestand aan.
2. Kijk eerst in `schemas/openaec.ifcx` of een begrip al bestaat en gebruik dat dan.
3. Geef nieuwe begrippen de naam `openaec::<tool>::<begrip>`.
4. Controleer met `python scripts/harmonize.py --controle` (Python 3, verder niets nodig).
5. Push rechtstreeks naar `main`. Een pull request is niet nodig.

Hetzelfde begrip met twee verschillende definities is een conflict. De controle
op GitHub wordt dan rood, en zolang het conflict er is komt er geen release.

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

Elk IFCX-bestand dat een tool opslaat, legt de schemaversie op twee plekken vast:

```json
{
  "header": { "openaecSchema": "2026.52.0" },
  "imports": [
    { "uri": "https://github.com/OpenAEC-Foundation/ifcx-schema/releases/download/v2026.52.0/openaec.ifcx" }
  ]
}
```

(De overige velden van `header` zijn hier weggelaten.) `openaecSchema` is een
eigen veld van OpenAEC, zodat een openvenster de versie kan tonen zonder het
hele bestand te lezen. `imports` is de verwijzing die IFCX zelf kent.

Elke tool toont welke schemaversie hij gebruikt, en in de details van het
openvenster de versie van het gekozen bestand.

## Licentie

[MPL-2.0](LICENSE). De bestanden in `upstream/` zijn van buildingSMART en
OpenUSD en houden hun eigen licentie. `parts/ifccad.ifcx` en
`examples/ifccad-huis.ifcx` komen uit [ifccad](https://github.com/OpenAEC-Foundation/ifccad).
