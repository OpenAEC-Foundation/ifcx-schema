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

Een bestand noemt de release van het schema in `imports`. Voor elke naam uit die release geldt
de definitie van de release. Neem die definities bij voorkeur niet ook op in `schemas`. Staat er
toch een afwijkende, dan gaat een lezer uit van de release en weigert hij het bestand niet. In
`schemas` horen alleen de namen die de release nog niet heeft.

## CAD-tekeningen

[IFCCAD](IFCCAD.md) beschrijft de afspraken over objectpaden, tekenvolgorde,
lagen, blocks en tekst. De definities staan in [ifccad.ifcx](ifccad.ifcx).
Voor een bestand met deze opbouw heeft een lezer de bijbehorende schemaversie nodig.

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

- Een duur is een ISO 8601-duur in dagen (`P3D`) of in minuten (`PT90M`), met een
  minteken als hij negatief is. Bij `WORKTIME` is het werktijd, bij `ELAPSEDTIME` gewone
  tijd met dagen van 24 uur. Het type staat in `durationType` voor de duren van een taak,
  in `lagDurationType` voor `timeLag` en in `levelingDelayType` voor `levelingDelay`.
  Het werk van een toewijzing (`plannedWork`, `actualWork`, `remainingWork`) is een
  hoeveelheid werk in minuten.
- Een moment is lokale tijd van het project, zonder tijdzone: `2027-06-01` of
  `2027-06-01T07:30`. Met alleen een datum gaat het over de hele dag. Een taak van 1 tot
  en met 2 juni heeft dus `earlyStart` `2027-06-01` en `earlyFinish` `2027-06-02`.
- `start` en `endExclusive` van een taak zijn hele dagen, voor wie alleen een balk tekent.
  `endExclusive` is de dag na de laatste dag. Ze volgen uit de momenten. Moet een taak
  later beginnen, zet dan `constraint` op `SNET` met die datum.
- `timeLagRatio` is een lag als deel van de duur van de voorganger: `0.25` is 25 %. Een
  relatie heeft `timeLag` of `timeLagRatio`, niet allebei.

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

## Definitie en plaatsing

Staat iets meer keren in een model, zoals een trap, dan is er een knoop met de definitie.
Elke plaatsing is een eigen knoop die met `inherits` naar de definitie wijst en een eigen
`usd::xformop` heeft. Een los begrip voor plaatsing is niet nodig.
