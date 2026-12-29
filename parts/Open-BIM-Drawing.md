# Aanzichten en herkomst van CAD-lijnen

[Open BIM Drawing #33](https://github.com/OpenAEC-Foundation/open-bim-drawing/issues/33)
legt de betekenis van de [projectieattributen](open-bim-drawing.ifcx) vast.
[IFCCAD #47](https://github.com/OpenAEC-Foundation/ifccad/issues/47) beheert de
CAD-geometrie, plaatsing en bewaring in IFCCAD en OpenCADDocument.

## Van een lijn naar het model en terug

Open [projectie.ifcx](../examples/projectie.ifcx). De onderstaande paden zijn
voor de leesbaarheid afgekort. Gebruik steeds de volledige UUID uit het bestand.

| Lijn | Aanzicht | Rol | Modelobjecten |
| --- | --- | --- | --- |
| `2fe347ff…` van 0 tot 200 mm | `26d1afd9…` | `Cut` | Wand `4ef5bff8…` en kolom `94389949…` |
| `4214b75a…` van 200 tot 1800 mm | `26d1afd9…` | `Projected` | Wand `4ef5bff8…` |

Een klik op de snijlijn vindt via `source.view` de plattegrond en via
`source.elements` beide objecten. Bouw voor selectie in de andere richting
een index van inkomende verwijzingen uit de samengestelde attributen.
De wand vindt twee lijnen, de kolom alleen de eerste. Bewaar geen afgeleide
lijst op de wand, de kolom of het aanzicht.

## Betekenis en validatie

### `openaec::projection::view`

Het aanzicht is een zelfstandig object met een blijvend UUID-pad. Het staat
los van het project, de layout, de lijnen en de blockdefinitie. Een
`Reference` bevat het originele pad als tekenreeks, volgens de
[afspraken voor objectpaden](README.md#pad-van-een-object).

| Veld | Verplicht | Betekenis |
| --- | --- | --- |
| `source` | ja | Verwijzing naar het bronproject met `bsi::ifc::class.code` gelijk aan `IfcProject`. |
| `storey` | nee | Verwijzing naar een `IfcBuildingStorey` in dit project. Levert het referentiepeil van de plattegrond. Bij verticale aanzichten alleen context. Objecten van andere verdiepingen kunnen bijdragen. |
| `kind`, `direction` | ja | Aanzicht en kijkrichting volgens de tabel hieronder. |
| `cutOffsetM` | alleen plattegrond | Eindige afstand met teken in meters boven het referentiepeil. Zonder bouwlaag is het referentiepeil Z = 0 van het project. |
| `originM` | alleen doorsnede en gevel | Drie eindige coördinaten [X, Y, Z] in projectmeters van de oorsprong op het verticale vlak. |
| `rightXY` | alleen doorsnede en gevel | Twee dimensieloze componenten [a, b] van de eenheidsvector naar rechts in beeld. |
| `depthM` | ja | Eindige afstand in meters, strikt groter dan nul, vanaf het vlak in de kijkrichting. |
| `output` | ja | Welke rollen uit de projectie zijn opgeslagen, zie onderstaande tabel. |
| `generator`, `generatorVersion` | nee | Naam en versie of commit van de generator in afzonderlijke velden. |
| `sourceRevision` | nee | Versie van de gebruikte brongegevens. Het bronpad blijft gelijk bij een andere revisie of bestandsnaam. |

| `kind` | `direction` | Vereist | Verboden | `output` |
| --- | --- | --- | --- | --- |
| `downwardPlan` | `negativeZ` | `cutOffsetM` | `originM`, `rightXY` | alle drie |
| `section` | `horizontal` | `originM`, `rightXY` | `cutOffsetM` | alle drie |
| `elevation` | `horizontal` | `originM`, `rightXY` | `cutOffsetM` | uitsluitend `projected-only` |

De drie velden die afhangen van het aanzicht zijn in IFCX afzonderlijk optioneel.
Controleer hun combinatie na samenstelling met de regels hierboven. Bij een
plattegrond ligt rechts langs +X, boven langs +Y en de kijkrichting langs −Z.
Bij een peil van 0 m, een offset van 1,20 m en een diepte van 1,30 m ligt de
snede op +1,20 m en de ondergrens op −0,10 m. De opgeslagen CAD-lijnen staan
hier in millimeters. De instelling van de aanzichten blijft in meters.
Als een opgegeven bouwlaag ontbreekt, blijft haar peil onbekend.

#### Doorsnede en gevel

Een doorsnede kan het gebouw snijden. Een gevel begint aan de buitenzijde
en toont alleen zichtlijnen. Bewaar het gekozen type ook bij een doorsnede
met alleen zichtlijnen. De opgeslagen oorsprong beschrijft het werkelijk gebruikte
vlak. Het automatisch verplaatsen van een gevel bij een latere modelwijziging
valt buiten deze definitie. Openen mag het vlak niet opnieuw bepalen.

Volg [ViewFrame::vertical](https://github.com/OpenAEC-Foundation/open-bim-drawing/blob/841851f55eeaba3d8bb0aa11f55c00ba58e85189/crates/bim-drawing/src/input.rs#L170-L209).
De lengte van `rightXY` mag maximaal 10⁻¹² van 1 afwijken. Boven is +Z en de
kijkrichting is [−b, a, 0]. Trek van een projectpunt de oorsprong af. Voor
het verschil [x, y, z] zijn de beeldcoördinaten [a·x + b·y, z] en de diepte
−b·x + a·y. Het kijkbereik loopt van 0 tot en met `depthM`. De definitie
bevat geen begrenzing in breedte of hoogte. Een bloktransformatie werkt pas
op de CAD-geometrie.

In het [voorbeeld](../examples/projectie-verticaal.ifcx) heeft de doorsnede
oorsprong [10, 20, 1] en `rightXY` [0.6, 0.8]. Punt [8.8, 23.4, 1.5] ligt
2 m naar rechts, 0,5 m omhoog en 3 m diep. Keer beide componenten van
`rightXY` om met dezelfde oorsprong. Het punt ligt nu 2 m naar links en
even hoog, op diepte −3 m en dus buiten beeld. Voor een gevel vanaf de
andere kant moet de auteur ook het vlak aan die kant plaatsen.

### `openaec::projection::source`

Plaats dit attribuut op het bestaande pad van elke gegenereerde CAD-entiteit.
Deze eerste proef gebruikt `ifccad::geom::lineSegment`. Alle velden zijn verplicht.

- `view` verwijst naar een object met `openaec::projection::view`.
- `role` is de rol van dit lijnstuk. Controleer die na samenstelling tegen het aanzicht.
- `elements` bevat één of meer verschillende verwijzingen naar bijdragende
  modelobjecten uit het bronproject. In deze proef zijn dat exemplaren van
  `IfcWall` en `IfcColumn`. Gebruik voor andere productklassen de IFC-typering van
  het bronmodel. Een project, een bouwlaag als referentiepeil, een CAD-laag
  en een typebeschrijving zijn geen bijdragende bouwelementen.
  De volgorde geeft geen voorkeursbron aan.

| `output` | Toegestane `role` |
| --- | --- |
| `cut-only` | `Cut` |
| `projected-only` | `Projected` |
| `cut-and-projected` | `Cut` en `Projected` |

Een lege bijdragenlijst, een dubbel pad, een verkeerd doeltype of een
strijdige rol is een fout. Een geldig pad naar een niet geladen modelobject
blijft onopgelost. Bewaar dan de bestaande geometrie en alle verwijzingen.
Koppel een opnieuw aangeleverd project via dezelfde project- en objectpaden.
Een gelijke naam of een overeenkomende vorm volstaat niet. Openen en opnieuw
koppelen starten geen projectie. Een ontbrekend aanzicht in de samengestelde
tekening is een onvolledige aanzichtbeschrijving en moet apart worden gemeld.

### `openaec::projection::blockView`

Een blockdefinitie voor één gegenereerd aanzicht draagt deze enkele
`Reference` naar het aanzicht, ook als zij leeg is. Alle gegenereerde leden
verwijzen met hun eigen `source.view` naar hetzelfde aanzicht. Handmatig
toegevoegde lijnen hebben geen verzonnen bronnen nodig. Bij losse lijnen
in een layout volstaan de verwijzingen op de lijnen.

Volg vanaf een instantie `inherits.block` en daarna de child-sleutel naar het
lid van de definitie. Lees de bronrelatie op dat lid. Bewaar voor selectie
van één zichtbare plaatsing ook het instantiepad. De twee instanties delen
twee lijnobjecten, zodat de wand in beide plaatsingen samen vier zichtbare
lijnvoorkomens heeft. De plaatsing komt uit `usd::xformop` op de instantie.
De tweede plaatsing kan dus draaien en schalen zonder de snijhoogte of
kijkrichting van het aanzicht te veranderen. Zie de [CAD-afspraken](IFCCAD.md)
voor eenheden, child-sleutels en tekenvolgorde.

## Toewijzing vanuit de generator

Volg voor **ieder** element van
[`DrawingSegment.contributors`](https://github.com/OpenAEC-Foundation/open-bim-drawing/blob/841851f55eeaba3d8bb0aa11f55c00ba58e85189/crates/bim-drawing/src/output.rs#L218-L224)
deze route in dezelfde `ProjectedView`.

1. Neem `attributions[i].origin.object` en zoek die index in `objects` op.
   Volg ook `objects[j].source` naar `sources`. Controleer de bronidentiteit
   vóór de vertaling naar het oorspronkelijke objectpad van dit project.
2. Gebruik de blijvende objectidentiteit en de koppeling met het IFCX-bronmodel.
   Bij een onzekere of alleen lokale identiteit is geen volledige bronrelatie
   beschikbaar. Meld dat en publiceer geen gedeeltelijke lijst als volledig.
   STEP-nummers, tijdelijke CAD-handles en indices in de uitvoer zijn geen paden.
3. Ontdubbel pas na omzetting naar bronpaden. Meerdere vlakken van dezelfde wand
   leveren één verwijzing op. Twee verschillende objecten die een lijn delen
   blijven beide aanwezig. Handhaaf de gesplitste intervallen wanneer de verzameling
   bijdragen verandert. Neem `ProjectionRole` over en pas de uitvoerkeuze toe.
4. Gebruik bij verticale aanzichten het opgeloste vlak in projectmeters.
   Herstel bij lokaal verschoven modelcoördinaten de projectoorsprong één keer.
   Trek bij invoer in de lokale projectiekern dezelfde verschuiving weer af.
   Gebruik voor een gevel `prepare_vertical` zonder snijlijnen. Filter bij een
   doorsnede de rollen volgens `output`. Een bouwlaag voegt hier geen Z-offset toe.
5. Zet de eindpunten op het aanzichtvlak van meters om naar tekeneenheden.
   Schrijf de CAD-geometrie en de bronrelatie op hetzelfde pad. Generatorversie,
   uitvoercontract en bronrevisie hebben ieder een eigen betekenis. Deze
   bronrelaties voorspellen geen lijnidentiteit bij een latere modelwijziging.

## Lees- en schrijfproeven voor IFCCAD

| Proef | Bestanden die samen horen |
| --- | --- |
| Alles in één bestand | [Aanzicht, model en losse lijnen](../examples/projectie.ifcx) |
| Losse lijnen met afzonderlijke laag | [Tekening](../examples/projectie-lijnen.ifcx), [projectielaag](../examples/projectie-laag.ifcx) en [model](../examples/projectie-model.ifcx) |
| Gedeeld blok met twee plaatsingen | [Bloktekening](../examples/projectie-blok.ifcx), dezelfde [projectielaag](../examples/projectie-laag.ifcx) en hetzelfde [model](../examples/projectie-model.ifcx) |
| Gedraaide doorsnede en gevel naast elkaar | [Verticale aanzichten](../examples/projectie-verticaal.ifcx) met het [model](../examples/projectie-model.ifcx) |

De plattegrondvoorbeelden zijn alternatieven met dezelfde lijnpaden. Laad er één per proef.
De verticale aanzichten hebben eigen lijnpaden. De wand levert er drie lijnen,
de kolom alleen de snijlijn. Alle voorbeelden bevatten handmatig gekozen testgeometrie.
Laat het model weg voor de offlineproef. In de bloktekening staat de instantie
op (5000, 1000) mm met 90° rotatie en schaal 2 als eerste in de tekenvolgorde.
De andere staat op (1000, 500) mm. De volgorde in `children` is bewust anders.

Voer beide controles uit vanuit de repository.

```sh
python scripts/harmonize.py --controle
python scripts/test_projection.py -v
```

De [controle](../scripts/projection.py) behandelt aanvullende attributen op
dezelfde UUID’s in deze voorbeelden. De [tests](../scripts/test_projection.py)
schrijven en heropenen IFCX als JSON en controleren onder meer de selectie,
de rollen, de blokken en het behoud van een gewijzigde lijn zonder bronmodel.
Ze implementeren geen algemene laagcompositie of CAD-import.

Herhaal bij [IFCCAD #47](https://github.com/OpenAEC-Foundation/ifccad/issues/47)
dezelfde proeven via de wekelijkse lezer, schrijver en OpenCADDocument.
Bewaar de afzonderlijke lagen bij opslaan. Controleer na heropenen de UUID’s,
child-sleutels, `drawOrder`, eenheden, revisie en alle bijdragen. Wijzig bij
ontbrekend model het begin van de snijlijn naar (37, 0) mm. Open opnieuw met
hetzelfde model onder een andere naam en controleer dat dit punt behouden is.
Als de schrijver een onbekend attribuut zou kwijtraken, moet hij dit vóór het
opslaan melden en de oorspronkelijke gegevens intact laten.

## Overgang en release

De proef uit #47 was lokaal. Behoud het UUID-pad van het aanzicht. Breng
bij de **IFCX-proef** de velden van `ifccad::projection` en de eventuele
aanvullende `ifccad::ifcView` samen in `openaec::projection::view`.
Neem het projectpad over, maak de richting expliciet en laat de layout en
plaatsing bij CAD. Neem een absolute hoogte uit `originM` niet nogmaals als
offset boven het peil op. Zet `ifccad::projectedGeometry` over naar
`openaec::projection::source` op dezelfde entiteit. Voeg voor het gedeelde blok
de definitieverwijzing toe. Behoud niet-ondersteunde proefgegevens afzonderlijk.

Bij `kind: vertical` uit de proef van #47 moet de auteur aangeven of het
een `section` of `elevation` is. Alleen `projected-only` geeft daarover geen
uitsluitsel. Controleer het coördinatenstelsel van `originM`, neem `rightXY`
over en gebruik `direction: horizontal`. Bewaar bij twijfel de oorspronkelijke
beschrijving totdat het type en de oorsprong bekend zijn.

Bestaande **externe IFC-XREF’s** houden `ifccad::ifcView` met verwijzing naar de
externe bron, optionele `storeyGlobalId` en `ifccad::ifcXrefDefinition`. Migreer
die nooit op grond van de aanwezigheid van een projectielaag. Test extern
herladen met en zonder bouwlaag afzonderlijk vóór een eventuele latere migratie.

De voorbeelden gebruiken `urn:openaec:schema:ontwikkeling` in `imports`.
De tags `v2026.52.0` en `v2026.52.1` bevatten de nieuwe definities nog niet.
Controleer bij de eerste compatibele release de drie definities in het
uitgegeven `openaec.ifcx` tegen [het gedeelde deel](open-bim-drawing.ifcx).
Noteer de exacte tag in [#33](https://github.com/OpenAEC-Foundation/open-bim-drawing/issues/33)
en bij #47 en gebruik de vaste release-URI volgens de [weekafspraak](../README.md).
