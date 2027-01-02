# Wijzigingen

Een tool gebruikt een vaste schemaversie. Bestaande bestanden blijven dus geldig. De
stappen hieronder horen bij het overstappen op de genoemde versie. Blijf de oude namen
lezen.

## Volgende weekrelease

### Open BIM Suite

Bestaande bestanden blijven geldig.

- Het deel van de suite heet nu `parts/open-bim-suite.ifcx`, naar de nieuwe naam van de repository.
  Het was `parts/open-3d-viewer.ifcx`.
- Nieuw onder `openaec::obs`: wat een model naast zijn elementen bewaart (projectgegevens, fasen,
  ruimten, staten, opgeslagen aanzichten, rekenmodellen), de bladen en tekeningen van het bestand
  waar het uit komt, texturen, splats en het energiemodel.
- Nieuw: `openaec::slabDefinition`, `openaec::systems`, `openaec::library::phase`,
  `openaec::aspect::mark`, `openaec::aspect::propertysets`, `openaec::issues` en
  `openaec::issueViewpoint`. Ze zijn van de suite alleen: bouw er niet op.
- `openaec::wallDefinition` kent ook een gebogen wand (`kind` is dan `arc`, met `bulge`) en een
  gekantelde (`tilt`).
- `standard` is optioneel bij `openaec::servicetype`: niet elk kanaaltype volgt een norm.
- Een regel van `openaec::drawingset` kan ook een peilmaat geven (`gives` is dan `level`) en uit
  staan (`off`).

## 2026.53.0

### Open Calc Studio

Alleen nieuwe, optionele gegevens. Bestaande bestanden blijven geldig.

- `openaec::calc::execution`: het afrekenen tijdens de uitvoering, met termijnen, mijlpalen,
  de vastgelegde aanneemsom en meer- en minderwerk.
- Bij `openaec::calc::contract` de ondertekenaars, de plaats en de keuze voor
  ondertekenvakken, en bij `openaec::calc::reportSettings` de ondertekening van een rapport.
- Bij een regel van `openaec::calc::measurements` het veld `source`: het rekenblad, de
  PDF-meting of het model waar de maat uit komt.
- Bij `openaec::calc::estimateLine` het veld `quantityPerItemUnit`: de hoeveelheid per
  eenheid van de post.
- Bij `openaec::calc::pdfSource` beschrijft `dxfFrame` het tekengebied van een DXF.
  Een meting kan ook vormen (`shapes`) bevatten. Het nieuwe type `count` staat voor
  een telling en kan als bron dienen voor een hoeveelheid of meetregel.
- Bij meerwerk in `openaec::calc::execution` verwijst `extraItem` naar een bestaande
  contractpost en geeft `extraQuantity` de extra hoeveelheid aan.

### Open Geotechniek Studio

- Nieuw: `openaec::geotechniek::placement` op een element (paal, damwand, fundering op
  staal) dat uit een geplaatste berekening komt, met de berekening, de module en de
  peilen van boven- en onderkant. `openaec::geotechniek::calculation` krijgt het
  optionele veld `placement`. Bestaande bestanden blijven geldig.

### Open Infra Studio

- Nieuw: de eigenschappen van de grondwaterpeilbuis, onder
  `openaec::infra::groundwater_tube::<eigenschap>`. Dat is de 48e soort. Bestaande
  definities zijn gelijk gebleven.

## 2026.52.2

### Alle tools: welke definitie geldt

- De [afspraak over definities in een bestand](parts/README.md#definities-in-een-bestand) is
  uitgebreid. De release blijft bepalen wat een gedeelde naam betekent. Nieuw is dat een optioneel
  veld dat een bestand zelf toevoegt, meetelt.
- Elk bronbestand houdt de release uit zijn eigen `imports`, ook in een project of pakket met
  andere releases. Zet gegevens niet stilzwijgend om naar een nieuwere release.

### Open BIM Drawing

- Een [doorsnede of gevel](parts/Open-BIM-Drawing.md#doorsnede-en-gevel) bewaart
  het verticale vlak met `originM` en `rightXY`. Alleen plattegronden gebruiken
  de verplichte snijhoogte `cutOffsetM`. Een gevel laat uitsluitend zichtlijnen toe.

- [Projectieaanzichten](parts/Open-BIM-Drawing.md) krijgen een eigen UUID.
  Gebruik `openaec::projection::view` voor de instellingen, `openaec::projection::source`
  voor alle bijdragen per lijn en `openaec::projection::blockView` op een gedeelde
  blockdefinitie. De bestaande externe IFC-verwijzingen van IFCCAD blijven ongewijzigd.
  De [voorbeeldbestanden](examples/projectie.ifcx) gebruiken het ontwikkelschema.

### Open Infra Studio

- Nieuw: de eigenschappen van alle 47 soorten objecten van Open Infra Studio, onder
  `openaec::infra::<soort>::<eigenschap>`. Ze komen uit de soortbestanden van
  Open Infra Studio, met `scripts/schema_part.py` in die repository. De definities die er
  al waren, zijn gelijk gebleven.
- Een keuzelijst bevat de waarden van alle versies van een soort. Bestanden van een
  oudere versie blijven dus geldig.
- Lengtes, hoogtes, oppervlakten, hoeken en vermogens staan in SI en hebben een
  `quantityKind`. `road_centreline::lanes` (aantal) en `road_centreline::level` (niveau
  boven of onder andere wegen) zijn getallen zonder eenheid.
- `pumping_station::capacity` is een debiet in m³/s. IFCX heeft daar geen `quantityKind`
  voor, dus de definitie is een getal zonder grootheid.
- Nieuw is `openaec::infra::revision`: hoe vaak het object is gewijzigd. Nieuw en optioneel
  bij `openaec::infra::origin` zijn `form`, `layer` en `row`: het formulier, de laag en de
  rij waar het object uit komt.
- Nieuw is `openaec::infra::vertical_position`: of het object op, boven of onder het
  maaiveld ligt, met de waarden van INSPIRE. Staat het attribuut er niet, dan is het niet
  opgegeven. Nieuw en optioneel bij `openaec::infra::origin` is `heightOrder`: het
  volgnummer in de hoogte zoals de leverancier het geeft, bijvoorbeeld de relatieve
  hoogteligging van de BGT.
- Nieuw is `openaec::drawing::subject`, in `parts/drawing.ifcx`: een getekend object wijst
  daarmee naar het ding dat het voorstelt.

### Open PDF Studio

- Nieuw: de definities van Open PDF Studio onder `openaec::pdf`, in
  `parts/open-pdf-studio.ifcx`, voor bladen, tekst, afbeeldingen, markeringen, metingen,
  telgroepen en de postenlijst. Ze vervangen de namen onder `opds::pdf`, die nooit in een
  release stonden. Geen wijziging aan gedeelde begrippen. Zie
  [parts/README.md](parts/README.md#open-pdf-studio-openaecpdf).

### IFCCAD

Deze versie verandert de opbouw van CAD-tekeningen. Gebruik voor oudere
bestanden het oorspronkelijk opgegeven schema en de bijbehorende lezer.
Alleen de import vervangen is geen conversie.

- Gebruik de schemarelease uit `imports` in plaats van `ifccad::drawing.profileVersion`.
  Numerieke objectpaden en uitgiftetellers maken plaats voor UUID's.
- Vervang `ifccad::entity` en `ifccad::layer` door afzonderlijke eigenschappen.
  Gebruik `usd::xformop` voor de plaatsing en `inherits.block` voor een instantie.
  Leg de volgorde afzonderlijk vast in `ifccad::drawOrder` en `ifccad::attributeOrder`.
- De vorm van `ifccad::text`, `ifccad::mText`, `ifccad::attributeDefinition`
  en `ifccad::blockAttribute` verandert. Tekstinhoud, opmaak en kenmerken van
  blockattributen krijgen afzonderlijke definities. De tekeningen in de
  release laten de nieuwe vorm zien.
- Gebruik in tabellen, tabelstijlen, gegevenskoppelingen en gegevenstabellen
  UUID-verwijzingen naar andere tekenobjecten. De nummers voor lokale
  celstijlen en veldrecords blijven integers.
- Nieuw zijn `ifccad::geom::mesh`, `ifccad::image` en externe bronnen van
  het type `image`. Ondersteuning in de lezers volgt per toepassing.

Zie [de CAD-afspraken en voorbeelden](parts/IFCCAD.md) voor de omzetting.

### Planning

De gedeelde begrippen krijgen alleen nieuwe optionele velden.

- Een planning van Open Planner Studio staat vanaf profiel 2.0.0 helemaal in
  `openaec::planning`. Daarvoor zijn er nieuwe velden bij `workplan`, `calendar`,
  `activity`, `resource`, `assignment` en `baseline`, zoals de duur, de berekende
  momenten, de speling, de constraint en het werk van een toewijzing. Wat ze betekenen,
  staat in [parts/README.md](parts/README.md#planning-openaecplanning).
- Nieuw bij `openaec::project::metadata`: `contact` en `logo`.
- Nieuw zijn `openaec::ops::v2::document`, `calendar`, `task`, `sequence`, `resource`,
  `assignment` en `baseline`. Daarin staat alleen wat van Open Planner Studio zelf is. De
  definities met dezelfde naam zonder `v2` blijven zoals ze waren, voor planningen van
  profiel 1.x.
- Nieuw zijn `schedule` bij `activity` en `workplan` bij `baseline`. Daarmee legt een
  bestand met meer planningen vast bij welke planning een taak of baseline hoort. Een
  `sequence` mag taken van verschillende planningen verbinden. Zie
  [parts/README.md](parts/README.md#planning-openaecplanning).

### Geotechniek

- Nieuw: twaalf begrippen van Open Geotechniek Studio onder `openaec::geotechniek`, voor
  sonderingen, grondlagen, grondmodel, palen en peilbuizen. Ze vervangen de namen onder
  `ogs::`, die nooit in een release stonden.
- Nieuw in `parts/ifc.ifcx`, van buildingSMART: `bsi::ifc::geotechnicalStratum`,
  `PiezometricHead`, `HydraulicConductivity` en `GroundwaterDepth`, en voor de
  georeferentie `points::array`, `epsg28992`, `epsg4326` en `epsg5709`.
- Nieuw: `openaec::geotechniek::projectFile`, het hele project voor de projectbestanden
  (`.ifcgis`, `.ifcgeo`) van Open Geotechniek Studio. Het vervangt `metadata.openGeoStudio` in
  de header. Blijf die plek lezen voor oudere bestanden.

### Open BIM Suite

- Nieuw: de definities van Open BIM Suite (repository `open-3d-viewer`) voor model,
  bibliotheek, tekeningen, controles, documenten, beheer en platform, in
  `parts/open-3d-viewer.ifcx`.
- Nieuwe domeinen: `drawing`, `classification`, `document` en `issue`.
- Nieuwe optionele velden bij `openaec::material` (`key`, `names`, `colour`, `hatch`,
  `sign`, `grade`, `exposure`, `hatches`), `openaec::materialLayers` (`name` en per laag
  `cavity`) en `openaec::links` (`part`: het doel telt maar voor een deel mee).
- De suite schrijft een deel van haar eigen begrippen zonder toolnaam, zoals
  `openaec::groups`. Ze zijn vastgelegd zoals ze in bestaande bestanden staan. Ze zijn van de
  suite alleen: bouw er niet op.

Te doen in Open BIM Suite. Blijf de oude vorm lezen.

| Nu | Wordt |
| --- | --- |
| `openaec::project` (betekent bij IFCX Explorer iets anders) | `o3v::project` |
| `openaec::profile` (idem) | `o3v::profile` |
| `openaec::links` in een bibliotheek | `o3v::libraryLinks` |
| `openaec::material` zonder `name` | `name` erbij |
| laag in `openaec::materialLayers` met de sleutel van het materiaal en `thickness` | verwijzing naar het materiaal en `thicknessM` |
| een document zonder relaties | `openaec::links` met `concerns` naar de elementen, op het document; `openaec::document::<id>` op een element blijft, zodat meer documenten over één element te stapelen zijn |
| `bsi::ifc::class` zonder `uri` | `uri` erbij |
| `Height`, `Length` en `Volume` als tekst met eenheid | getal in m of m³ |
| `null` bij een leeg veld, zoals `crop` | veld weglaten |
| lege `imports` | de release van het schema |

### Open Requirements Studio

- Nieuw: `openaec::requirements::project`, de moduleboom met de invoer per module. Het
  vervangt `ors::project`, dat nooit in een release stond en het project als JSON-tekst
  bevatte.
- Een gewoon project van Open Requirements Studio heeft hetzelfde bladformaat als een
  project van Open CalcSheet Studio. Daar gelden de definities uit
  `parts/Open-CalcSheet-Studio.ifcx`; ze staan niet dubbel in het deel van Requirements.

## 2026.52.1

- Gedeelde begrippen staan per domein. De namen zijn gelijk gebleven, behalve hieronder.
- De officiële IFC-eigenschappen (`prop@v5a`) staan in `upstream/`.
- `openaec::planning::activity` is de definitie van Open Planner Studio.
  De definitie uit 2026.52.0 past daar niet bij: `predecessor` en `status` zijn vervallen,
  `name` en `predefinedType` zijn verplicht. Lees `predecessor` uit een bestand met 2026.52.0
  als een `openaec::planning::sequence` van de voorganger naar de taak, met `FINISH_START` en
  zonder `timeLag`. `status` heeft geen opvolger. Meld bij een omzetting wat vervalt.
- Nieuw: `openaec::work`, `openaec::work::reference`, `openaec::ifc4::element` en
  `bsi::ifc::prop::OperationType`.
- Nieuwe optionele velden bij `openaec::opening`, `openaec::quantity`,
  `openaec::project::metadata` en `openaec::source::embeddedFile`.
- De schemaversie staat alleen nog in `imports`, zie de README.
- Het pad van een object met een `GlobalId` is de UUID die daarin zit, zie `parts/README.md`.
- De definities van Open BIM Studio, ifccad en IFCX Explorer hebben nu velden. Alleen
  `openaec::properties` blijft vrij, en `ifccad::multiLeaderBranches`,
  `ifccad::multiLeaderContent` en `ifccad::multiLeaderBlockLabels` blijven leeg omdat
  bestanden daar `{}` schrijven.
- Open Frame Studio legt ook profielen, vulling, sierwerk en verbindingen vast.
- Het schemabestand van de release staat op één regel, zodat het kleiner is.
- De controle toetst nu ook de definities zelf en de waarden in de voorbeelden.

| Verdwenen | Gebruik nu |
| --- | --- |
| `openaec::precast::element`, `openaec::stair::element` | `openaec::ifc4::element` |
| `openaec::office::payload` | `openaec::source::embeddedFile`; `content` heet daar `data` |
| `openaec::pile` | `openaec::foundation::pile` |
| `openaec::sounding` | `openaec::cpt`; de meetwaarden van IFCX Explorer staan in `openaec::explorer::cptProfile` |
| `openaec::cost::costItem` | `openaec::cost::estimateItem` |
| `openaec::foundation::pilePlan` van IFCX Explorer | `openaec::foundation::pilePlan` van Pile Plan Studio, met `variantId`; de invoer van IFCX Explorer staat in `openaec::explorer::pilePlanInput` |

Alle tools schrijven `header.openaecSchema` niet meer. Daarnaast per tool:

| Tool | Te doen bij de overstap |
| --- | --- |
| IFCX Explorer | De vervangen namen uit de tabel hierboven. Een taak heeft nu `name` en `predefinedType`; een voorganger is een eigen `openaec::planning::sequence`. |
| Open BIM Studio | Schrijf naast de eigen `opening` ook `openaec::opening`, met maat, `exteriorDirection` en `OperationType`. Schrijf `openaec::project::metadata`. |
| Open Calc Studio | Zoek de schemaversie eerst in `imports`. Schrijf `openaec::project::metadata`. Verwijs vanuit een post met `openaec::work::reference` naar het werk. |
| Open Frame Studio | `hingeSide` ook als `bsi::ifc::prop::OperationType` schrijven. |
| Open Infra Studio | `manhole::rotation` heeft nu de grootheid `Plane angle` en staat dus in radialen. |
| Open Office Studio | `openaec::source::embeddedFile` schrijven. |
| Open Planner Studio | De schemaversie in `imports` zetten. Verwijs vanuit een taak met `openaec::work::reference` naar het werk. |
| Open Precast Concrete Studio | `openaec::ifc4::element` schrijven. Lees de versie uit `imports`. `data` moet een lijst zijn; nu is het een object. |
| Open Stair Studio | `openaec::ifc4::element` schrijven. Plaatsing met `inherits` en `usd::xformop`, zie `parts/README.md`. |
| Pile Plan Studio | `quantityKind` is weg bij waarden in mm en kN, want die staan niet in SI. Neem `parts/pile-plan-studio.ifcx` en `parts/foundation.ifcx` over in het eigen profiel. |
| ifccad | Vijf kleuren, twee keuzelijsten en drie tellers in het profiel waren onvolledig of niet in de taal van IFCX. Neem `parts/ifccad.ifcx` over. |
