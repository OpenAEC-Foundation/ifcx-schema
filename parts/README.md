# De gedeelde begrippen gebruiken

Welke velden een begrip heeft, staat in het bestand van het domein. Hier staat wat ze
betekenen en hoe ze samenwerken. Een verwijzing wijst altijd naar waar iets van
afhangt, zoals in de [modelleerregels](https://github.com/OpenAEC-Foundation/ifcx/blob/main/architecture/modelling-principles.md).

## Pad van een object

Heeft een object een `GlobalId` uit IFC, dan is zijn pad de UUID die daarin zit: dezelfde
128 bits, in kleine letters met streepjes. `3cHSOn1B5Vx8wg_ICwfkOC` wordt
`e645c631-04b1-5fec-8eaa-f9233aa6e60c`. Zo verwijzen een planning, een begroting en een
model naar hetzelfde object, ook als ze het uit een IFC-bestand halen. Een object dat uit een
IFCX-bestand komt, houdt het pad uit dat bestand.

## Definities in een bestand

Een bestand noemt één release van het schema in `imports`. Neem de definities uit die release
bij voorkeur niet ook op in `schemas`; daar horen alleen de namen die de release nog niet heeft.
Staat er toch een definitie van een gedeelde naam, dan bepaalt de release de betekenis. De
volgorde van de lagen telt alleen voor waarden.

| Definitie in het bestand | Wat geldt | Melding |
| --- | --- | --- |
| gelijk aan de release | release | geen |
| mist optionele velden of keuzes (oude kopie) | release | informatie |
| voegt een optioneel veld toe | release, aangevuld met dat veld | informatie, met het bestand erbij |
| wijzigt een type, eenheid of verplicht veld, of voegt een keuze toe | release | waarschuwing bij de definitie, fout bij elke waarde die niet past |
| naam staat niet in de release | het bestand | geen; een fout als twee bestanden verschillen |

Een lezer kan het bestand altijd openen en tonen, met beide definities en waar ze vandaan komen.
Een waarde die niet past, verwerkt hij niet stilzwijgend.

**Bestanden met verschillende releases**

- Elk bronbestand wordt gelezen en gecontroleerd met de release uit zijn eigen `imports`. Een
  begroting toevoegen aan een project verandert dus niets aan de geldigheid van de planning.
- Bundelen en uitpakken veranderen de uitkomst per bron niet. Een pakket bewaart daarom per bron
  de `imports`. Hoe een pakket dat doet, ligt nog niet vast.
- Gebruikt een tool gegevens uit meer bronnen samen, dan kijkt hij per begrip of de definities bij
  elkaar passen. Verschillen ze alleen in optionele velden, of mist de ene keuzes, dan kan dat
  zonder meer. Anders is een omzetting nodig, en die doet een tool alleen als de gebruiker erom vraagt.

De [voorbeelden](../examples/definities) laten dit zien: `aangevuld.ifcx`, `gewijzigd.ifcx`, en
`planning.ifcx` met `begroting.ifcx`, elk met een eigen release. De verwachte uitkomsten staan in
[test_definities.py](../scripts/test_definities.py).

## CAD-tekeningen

[IFCCAD](IFCCAD.md) beschrijft de afspraken over objectpaden, tekenvolgorde,
lagen, blocks en tekst. De definities staan in [ifccad.ifcx](ifccad.ifcx).
Voor een bestand met deze opbouw heeft een lezer de bijbehorende schemaversie nodig.

[Open BIM Drawing](Open-BIM-Drawing.md) legt onder `openaec::projection` vast
uit welk aanzicht en welke modelobjecten een getekende lijn voortkomt.
De [definities](open-bim-drawing.ifcx) gelden voor losse lijnen en gedeelde blocks.

## Sparing (`openaec::opening`)

- `host` is het element waar de sparing in zit, `fills` wat erin komt. `fills` mag leeg
  zijn, en zegt niet dat de sparing helemaal gevuld is. Een trap in een groter trapgat
  staat dus gewoon in `fills`.
- De maat staat op dezelfde knoop in `bsi::ifc::prop::Width`, `Height` en `Depth`, in
  meters. Geef die altijd mee, ook bij een lege sparing. Is de vorm niet rechthoekig,
  voeg dan een `usd::usdgeom::mesh` toe.
- Zonder eigen vorm is de sparing een blok vanaf het nulpunt van zijn eigen
  `usd::xformop`: `Width` langs de X-as, `Depth` langs de Y-as en `Height` langs de Z-as,
  alle drie in positieve richting. In een wand ligt het nulpunt dus in een onderhoek op
  een van de wandvlakken. De Y-as loopt altijd door de dikte van `host`, ook in een vloer.
- In een scheve wand blijven onder- en bovenkant van de sparing vlak en helt alleen de Z-as
  mee. De plaatsing is dan geen zuivere draaiing. Pas als lezer de hele matrix toe, of sla de
  sparing over met een melding.
- `exteriorDirection` is de richting naar buiten: een vector met lengte 1 in het
  assenstelsel van `host`. Laat het veld weg als geen van beide kanten buiten is.
- De draairichting van een deur of raam staat op de deur of het raam zelf, in
  `bsi::ifc::prop::OperationType`, met de waarden uit IFC 4.3, zoals `SINGLE_SWING_LEFT`.
  Zoals in IFC draait de deur of het raam open naar de positieve Y-as van zijn eigen
  plaatsing, en zijn links en rechts gezien in die richting. Een deur die naar buiten
  draait, heeft dus een plaatsing met de Y-as naar buiten. Wijst de Y-as de andere kant op,
  laat `OperationType` dan weg.

## Hoeveelheid (`openaec::quantity`)

Elke hoeveelheid is een eigen knoop. Een element met vijf hoeveelheden heeft er dus vijf
knopen bij. `element` verwijst naar het element, `name` is de naam (`NetVolume`) en
`quantitySet` de set uit IFC (`Qto_StairFlightBaseQuantities`). `formula` zegt hoe het
getal is bepaald. Komt het rechtstreeks uit een model, zet daar dan de bron.

## Werkzaamheid (`openaec::work`)

Leveren en heien van dezelfde palen zijn twee werkzaamheden. `elements` zegt om welke
objecten het gaat. Een taak en een begrotingspost verwijzen allebei met
`openaec::work::reference` naar het werk, en niet naar elkaar.

Verdeelt de planner het werk over meer taken, dan noemt elke taak in `elements` zijn
eigen deel. Zonder `elements` gaat de verwijzing over het hele werk. Tel de hoeveelheid
en de prijs bij het werk, nooit per taak. [heiwerk.ifcx](../examples/heiwerk.ifcx) laat
dat zien: twee taken van drie palen, en een post voor alle zes.

`openaec::links` blijft bestaan voor bestaande bestanden. Gebruik het niet voor nieuwe
koppelingen tussen tools.

## Planning (`openaec::planning`)

Een planning staat helemaal in deze begrippen. Een tool zet er alleen naast wat geen
andere tool nodig heeft, in zijn eigen deel.

**Meer planningen in een bestand**

- Een planning is een `workplan` met een `schedule` dat ernaar verwijst. Een bestand kan
  meer planningen bevatten, bijvoorbeeld een per ploeg.
- Een taak zonder `parent` noemt in `schedule` het werkschema waar ze bij hoort. Een taak
  met een ouder hoort bij het werkschema van haar ouder.
- Een baseline noemt in `workplan` het werkplan waar ze bij hoort.
- Heeft het bestand één werkschema, dan hoort een taak zonder ouder en zonder `schedule`
  daarbij. Heeft het één werkplan, dan hoort een baseline zonder `workplan` daarbij. Zijn er
  meer, dan hoort ze bij geen planning. Een lezer toont haar apart en kiest niet zelf een
  planning.
- Een `sequence` mag taken van verschillende planningen verbinden. Een tool die één
  planning opent, toont de taak van de andere planning met haar momenten en bewaart de
  relatie.
- Een toewijzing hoort bij de planning van haar taak. Kalenders en resources horen bij
  geen planning in het bijzonder: meer planningen kunnen dezelfde gebruiken.

**Duur en moment**

- Een duur is een ISO 8601-duur in dagen (`P3D`) of in minuten (`PT90M`), met een
  minteken als hij negatief is. Bij `WORKTIME` is het werktijd op de kalender, bij
  `ELAPSEDTIME` gewone tijd met dagen van 24 uur. Het type staat in `durationType` voor de
  duren van een taak, in `lagDurationType` voor `timeLag` en in `levelingDelayType` voor
  `levelingDelay`. Het werk van een toewijzing (`plannedWork`, `actualWork`,
  `remainingWork`) is een hoeveelheid werk in minuten.
- Een moment is lokale tijd van het project, zonder tijdzone: `2027-06-01` of
  `2027-06-01T07:30`. Alleen `statusDate` en `createdAt` mogen een tijdzone hebben.
- Met alleen een datum gaat een moment over de hele dag. Een taak van 1 tot en met 2 juni
  heeft dus `earlyStart` `2027-06-01` en `earlyFinish` `2027-06-02`.

**Taak (`activity`)**

- `start` en `endExclusive` zijn hele dagen, voor wie alleen een balk tekent.
  `endExclusive` is de dag na de laatste dag. Ze volgen uit de momenten. Moet een taak
  later beginnen, zet dan `constraint` op `SNET` met die datum.
- `place` is de plaats van de taak onder haar ouder, geteld vanaf 0. Bij een taak zonder
  ouder telt elke planning apart. Zonder `place` geldt de volgorde in het bestand.
- In `splits` is `after` de tijd vanaf het begin van de taak tot de onderbreking, met de
  onderbrekingen ervoor meegeteld. `gap` is hoe lang de onderbreking duurt. Beide zijn
  werktijd op de kalender van de taak.
- Een waarde in `customFields` staat in `text`, `number` of `boolean`, naar het type in
  `customFieldDefs` van het werkplan. Een datum staat in `text`, als datum of moment in
  ISO 8601. `integer` en `cost` staan in `number`.

**Kalender (`calendar`)**

- In `workDays` en in de sleutels van `workTime.byWeekday` is 1 maandag en 7 zondag.
- `workStartHour` en `workEndHour` zijn uren na middernacht, met decimalen: `7.5` is
  07:30. `breakStartMinute` is in minuten na middernacht, `breakDurationMinutes` in
  minuten. `hoursPerDay` is het aantal werkuren per dag. Daarmee reken je een duur in
  dagen om naar uren.
- `start` en `end` van een band in `workTime` en in `workingExceptions` zijn minuten na
  middernacht. De minuut `end` hoort niet meer bij de band.
- Staat `workTime` er, dan geldt alleen dat. De losse velden gelden alleen zonder
  `workTime`.
- `exceptionTimes[].end` en `workingExceptions[].endDate` zijn de laatste dag die
  meetelt. Een uitzondering in `workingExceptions` zonder `bands` is een werkdag met de
  gewone werktijd van die dag van de week.

**Resource en toewijzing**

- `maxUnits` is wat een resource per werkdag aankan: `1` is één persoon of machine, de
  hele dag. `availability` verandert dat vanaf `from`.
- `scheduleUsage` is hoeveel daarvan een toewijzing per werkdag vraagt, op dezelfde schaal.
  `plannedUsage` is wat er oorspronkelijk gepland was.
- `contourValues` zijn 21 gewichten. Het eerste is altijd `0`. De andere twintig verdelen
  het werk over twintig gelijke stukken van de taak. Alleen de verhouding telt, de som doet
  er niet toe. Zonder `contourValues` geldt de vorm in `scheduleContour`.
- `costPerHour` en `cost` zijn bedragen zonder munteenheid. Een planning noemt geen
  munteenheid. `cost` is het bedrag van een toewijzing aan een kostenresource (`isCost`).

**Baseline**

- `projectDuration` is de duur van het project in werkdagen van de projectkalender.
- `tasks[].duration` is de duur van de taak toen de baseline werd gemaakt, in dagen zoals
  de taak telde: werkdagen, of dagen van 24 uur bij een taak met `ELAPSEDTIME`. De rij
  noemt dat type niet.
- `createdAt` is wanneer de baseline is gemaakt.

## Projectgegevens (`openaec::project::metadata`)

`contact` en `logo` horen bij de organisatie in `organization`: haar adres en
contactgegevens, en haar logo als data-URL (`data:image/png;base64,…` of
`data:image/jpeg;base64,…`).

## Gegevens uit IFC4 (`openaec::ifc4::element`)

Voor wie een element uit IFC4 zonder verlies wil meenemen. `propertySets` en
`quantitySets` hebben de vorm `{ "<set>": { "<naam>": { "value": 1.2, "unit": "METRE" } } }`.
Wat ook een gedeeld begrip heeft, zoals materiaal, schrijf je daar ook.

## Ingesloten bestand (`openaec::source::embeddedFile`)

`data` is de inhoud in base64. `byteLength` en `sha256` gaan over de oorspronkelijke
bytes. Met `sha256` controleert een lezer of het bestand heel is.

## Sondering en grond (`openaec::cpt`, `openaec::geotechniek`)

- Open Geotechniek Studio schrijft per sondering `openaec::cpt`, met `x` en `y` in RD in
  millimeters en in `sourceId` het kenmerk uit het project. `number` is het volgnummer in
  dat bestand.
- De meetreeksen staan op dezelfde knoop in `openaec::geotechniek::cpt::qc`, `fs`, `rf` en
  `u2`. `depth` is in meters onder maaiveld, `unit` is de eenheid van `value`.
- Niveaus (`groundLevel`, `topLevel`, `tipLevel`) zijn meters ten opzichte van NAP.
- Stijghoogte, doorlatendheid en grondwaterdiepte staan in `bsi::ifc::prop::PiezometricHead`,
  `HydraulicConductivity` (m/s) en `GroundwaterDepth`.
- `openaec::geotechniek::projectFile` staat op de knoop van het project en houdt in `content` het
  hele project van Open Geotechniek Studio vast, om het zonder verlies te heropenen. `format` is
  de versie van die inhoud. Andere tools lezen de gedeelde begrippen ernaast.

## Tekenstandaard (`openaec::drawing`)

Een `standard` is een set afspraken, zoals die voor Nederland. Pennen, lijnpatronen, lijnen,
tekststijlen en soorten tekening noemen met `standard` de sleutel van hun set. Een `line`
combineert een pen en een patroon (`linestyle`). Maten op papier (`width`, `dashes`,
`height`) zijn in millimeters. `names` geeft de naam in het Nederlands, Engels, Duits en Frans.

`openaec::viewtemplate` zegt per klasse of code wat een aanzicht toont en hoe,
`openaec::drawingset` welke labels en maten erin komen, `openaec::housestyle` hoe het blad
eruitziet. Een arcering (`openaec::hatch`) is een tegel in millimeters, met y naar beneden.

## Document (`openaec::document`) en opmerking (`openaec::issue`)

- `status` volgt ISO 19650: `work`, `shared`, `published` of `archived`. `file` is het pad
  in de projectmap, `path` het pad vanaf het IFCX-bestand.
- Een opmerking heeft dezelfde velden als een onderwerp in BCF. `openaec::links` op dezelfde
  knoop zegt waar ze over gaat: `remarks` wijst naar het document, `concerns` naar een
  element. `at` is de plek op de bladzijde in PDF-punten, `world` de plek in het model in meters.

## Open BIM Suite

Lengten in het model zijn in meters. Het getekende aanzicht (`o3v::view::plan`,
`o3v::view::section`, `o3v::view::3d`) is een eigen knoop. `o3v::sheet` plaatst aanzichten op
een blad: `paper` en `at` zijn meters op papier, `at` vanaf de hoek linksonder. `openaec::obs::modelElement` heeft wat de suite
nodig heeft om een element opnieuw te maken; `openaec::wallDefinition` en
`openaec::materialLayerSetUsage` staan ernaast voor andere lezers.

## Georeferentie (`points::array`, `epsg…`)

Zoals in het voorbeeld van buildingSMART: een knoop met een punt in `points::array` en
hetzelfde punt in een of meer coördinatenstelsels. `epsg28992` is RD en `epsg5709` is NAP,
in meters. `epsg4326` is WGS84, in graden.

## Definitie en plaatsing

Staat iets meer keren in een model, zoals een trap, dan is er een knoop met de definitie.
Elke plaatsing is een eigen knoop die met `inherits` naar de definitie wijst en een eigen
`usd::xformop` heeft. Een los begrip voor plaatsing is niet nodig.

## Open PDF Studio (`openaec::pdf`)

Open PDF Studio schrijft een PDF als bladen met hun inhoud en markeringen. Maten op papier
zijn in meters, hoeken in radialen. Het nulpunt van een blad ligt linksonder, x naar rechts en
y omhoog. Wat al een gedeeld begrip heeft, staat daar:

| Gegeven | Gedeeld begrip |
| --- | --- |
| bronbestand | `openaec::document` op de wortel (`kind` `pdf`) |
| de PDF zelf, en de data van een afbeelding | `openaec::source::embeddedFile` |
| gemeten en getelde hoeveelheid | een knoop `openaec::quantity`, in m, m2, m3, rad of st, met `element` naar de markering, de telgroep of de begrotingsregel |
| geprijsde begrotingsregel | `openaec::cost::estimateItem` |
| opmerking, reviewstatus en antwoorden | `openaec::issue` op de knoop van de markering, met `openaec::links` (`remarks`) naar de wortel. `at` is in PDF-punten vanaf linksonder, `status` is de status uit de app of `open`, `source.markup` de `id` van de markering |
| naam van een groep, post of regel | `openaec::label` |

De eigen begrippen:

**`openaec::pdf::document`** (wortel): `generator` (naam van het programma), `createdAt`,
`pageCount` (bladzijden van de PDF), `exportedPages` (welke erin zitten), `beta`, en
`classCounts` (aantal markeringen per IFC-klasse: `class`, `count`).

**`openaec::pdf::sheet`** (blad): `pageNumber`, `label` (paginalabel), `widthPt` en `heightPt`
(getoonde maat in punten), `rotationDeg` (`/Rotate`), `cropBoxPt`, `scaleDenominator` (N van
1:N), `scale` (dezelfde schaal als tekst), `origin` (plaats van het blad in het model), `counts`
(`paths`, `texts`, `images`, `annotations`), `truncated` (totalen als een grens is bereikt) en
`skipped` (wat niet is meegenomen: `inlineImages`, `shadings`, `invisibleText`,
`undecodableText`, `nestedForms`).

**`openaec::pdf::layer`** (laag of groep): `kind` (`drawing`, `text`, `raster`, `annotations`),
`name`, `source` (`pdf-content`, `pdf-ocg`, `app-annotations`, `annotation-layer`).

**`openaec::pdf::style`** (stijlknoop): `stroke` en `fill` (RGB, 0 tot 1), `lineWidth`,
`dashed`, `fillRule`.

**`openaec::pdf::text`** (tekstregel): `value`, `fontSize`, `font`, `rotation`.

**`openaec::pdf::image`** (beeldknoop): `widthPx`, `heightPx`, en `omitted` als de beelddata
ontbreekt (de reden).

**`openaec::pdf::placement`** (gebruik van een afbeelding): `matrix` `[a,b,c,d,e,f]`, van het
eenheidsvierkant naar het blad.

**`openaec::pdf::annotation`** (markering): `id`, `type` (soort markering in de app), `name`,
`subject`, `author`, `text`, `layer`, `createdAt`, `modifiedAt`, `color`, `fillColor`, `opacity`,
`lineWidth`, `lineStyle`, `fontFamily`, `fontSize`, `rotation`, `holes` (gaten in een vlak),
`areas` (de vlakken van een tekstmarkering), `hatchPattern`, `systemType` (systeemtype),
`dimensionType` (maatlijntype) en `properties` (eigenschappen voor de IFC-klasse, zoals
wanddikte of profiel). De vorm staat in `usd::usdgeom::basiscurves` of `usd::xformop` op
dezelfde knoop, de IFC-klasse in `bsi::ifc::class`.

**`openaec::pdf::leaders`** (aanhaallijnen): per lijn `knee` (knik), `tip` (punt) en `endStyle`.

**`openaec::pdf::statusHistory`** (verloop van de review): per stap `status`, `by`, `at`, en
`model` en `label` zoals de status in de PDF stond.

**`openaec::pdf::measurement`** (meting): `kind` (`length`, `perimeter`, `area`, `angle`),
`value` en `unit` zoals op de tekening, `text` (de getoonde tekst), `precision`, `depth` (diepte
of dikte) en `scaleDenominator` (de schaal waarmee is gemeten). De hoeveelheid in SI-eenheden
staat in een `openaec::quantity` onder de markering.

**`openaec::pdf::scale`** (schaalgebied of schaalstok): `kind` (`region`, `bar`),
`denominator`, `text`, `unit`.

**`openaec::pdf::countGroup`** (telgroep): `id`, `name`, `color`, `markerStyle`, `symbol`. Het
aantal staat in een `openaec::quantity` onder de groep.

**`openaec::pdf::countMark`** (telmarkering): `group` (verwijzing naar de telgroep) en `number`.

**`openaec::pdf::itemList`** (postenlijst van het document): `version`, `currency` en `columns`
(eigen kolommen: `key`, `name`, `type`, `choices`, `decimals`, `total`, `confidential`,
`formula`). De posten en de begrotingsregels zijn de kinderen.

**`openaec::pdf::item`** (post): `id`, `code`, `description`, `unit`, `quantityFrom` (waar de
hoeveelheid vandaan komt), `formula`, `price`, `fields` (waarden van eigen kolommen: `key` met
`text`, `number` of `boolean`) en `components` (`item` met `formula`).

**`openaec::pdf::itemAssignment`** (post van een markering): `item` en `overrides` (alleen wat
afwijkt: `code`, `description`, `unit`, `price`, `fields`).

Een begrotingsregel is een eigen knoop met `openaec::links` (`item`) naar haar post, een
`openaec::quantity` eronder en, als de post een prijs heeft, `openaec::cost::estimateItem`. De
definitie van een post staat los van de regel, omdat `estimateItem` een prijs en een
hoeveelheid vraagt.
