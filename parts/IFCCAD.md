# IFCCAD in het weekschema

[ifccad.ifcx](ifccad.ifcx) bevat de CAD-definities. Een tekening kiest via
`imports` de versie van het [gedeelde schema](../schemas/openaec.ifcx).
In de bronvoorbeelden staat `urn:openaec:schema:ontwikkeling`. Bij het maken
van een weekrelease wordt dat de URL van het schema van die release.
De gegevensversie van de tekening in `header.dataVersion` staat hier los van.

## Identiteit en volgorde

Een zelfstandig object heeft een UUID als `path`. In `children` heeft ook
iedere koppeling een eigen UUID als sleutel. De waarde is het pad van het
doelobject. Een adres als `instantie/sleutel` volgt die koppeling na
overerving. Bij herschikken blijven de sleutels gelijk. Bij bewuste vervanging
in dezelfde rol kan de sleutel blijven bestaan terwijl het doel verandert.
Controleer dan of bestaande overrides voor het nieuwe doel mogen gelden.

Een layout of blockdefinitie vermeldt alle eigen sleutels precies eenmaal in
`ifccad::drawOrder`. De instantie vermeldt de sleutels van haar ingevulde
blockattributen in `ifccad::attributeOrder`, inclusief losstaande attributen.
Ook een lege lijst is expliciet. De sterkste opgegeven lijst vervangt de
hele eerdere lijst. Controleer na compositie op ontbrekende, onbekende en
dubbele sleutels. De volgorde in `data` of `children` heeft geen tekenbetekenis.

De voorbeelden gebruiken UUIDv8 met een sessieprefix en een 32-bits teller.
Bewaar bestaande UUID's bij opslaan. Een nieuwe schrijfsessie gebruikt een
nieuwe prefix voor nieuwe identiteiten. Interne nummers en uitgiftetellers
van de CAD-toepassing horen niet in het weekschema.

## Blocks, lagen en tekst

Een instantie verwijst met `inherits.block` naar een node met
`ifccad::blockDefinition`. De geometrie staat eenmaal bij de definitie.
Bewaar de verwijzing bij compositie om de definitie terug te kunnen vinden.
Een laag wordt aangewezen door `ifccad::entity::layer`. Los de modus
`ByLayer` op met de eigenschappen van die laag.

Een gekoppeld blockattribuut gebruikt de sleutel van de attribuutdefinitie.
De instantie kan per eigenschap een waarde opgeven. Een ontbrekende
eigenschap volgt de definitie. Ook `false`, nul en een expliciet gekozen
`ByLayer` kunnen een eerdere waarde overschrijven. Vergelijk bij import
geen waarden om te raden welke eigenschappen de definitie moeten volgen.

`ifccad::attribute::detachedIdentity` reserveert samen een object-UUID
(`path`) en een koppelings-UUID (`childKey`) voor het losmaken van het
attribuut. Zolang het attribuut gekoppeld blijft, geldt het overgeërfde
adres. Een zelfstandig attribuut heeft een eigen koppeling in `children`.

## Verwijzingen in tabellen

Een verwijzing naar een ander tekenobject bevat het UUID-pad van dat object.
De volgende velden hebben daarom het type `Reference`, ook in een sjabloon.

| Veld | Doel |
| --- | --- |
| `styleId` op het tabelraster | Tabelstijl |
| `textStyleId` in een opmaak | Tekststijl |
| `linePattern.value` bij een expliciet randpatroon | Lijnpatroon |
| `block.definitionId` in een cel | Blockdefinitie |
| `attributes[].definitionId` in de celinhoud van een block | Attribuutdefinitie |
| `dataLinks[].linkId` | Gegevenskoppeling |
| `customTargets[].objectId`, `owner.entityId`, `objectTargets[]` | Entiteit |

Bij getypeerde celwaarden en veldcodes bepaalt `kind` het type van `value`.
Bij `object` is dat een UUID-pad. Bij `cells` verwijst een eventueel
`value.tableId` met een UUID naar de andere tabel. Controleer het doel
en het type bij het inlezen. Een gewone tekst of integer blijft een celwaarde.

Binnen een tabelstijl blijven de nummers voor celstijlen lokaal. Zo is
`styleId` op een rij, kolom of cel een integer. Ook de interne nummers
van een veld en zijn kinderen blijven integers. Die nummers verwijzen
niet naar zelfstandige nodes.

## Plaatsing en nauwkeurigheid

`usd::xformop.transform` is een affiene 4×4-matrix voor rijvectoren met de
translatie in de laatste rij. Pas het basispunt van de blockdefinitie één keer
toe. De plaatsing van een attribuut is lokaal ten opzichte van de instantie,
die van ingebedde MText ten opzichte van de omhullende tekst. Zonder lokale
waarde geldt de geërfde plaatsing of, als die ontbreekt, de identiteit.
Een expliciete identiteitsmatrix kan een geërfde plaatsing opheffen.

Twee aanvullende eigenschappen bewaren CAD-gegevens bij het terugrekenen.

- `ifccad::transform::factors` bewaart de assen en eventueel de oorspronkelijke
  rotatie en schaal met teken. Deze ontbinding moet dezelfde plaatsing als de
  matrix opleveren. Pas haar niet nogmaals toe.
- `ifccad::transform::roundoff` bewaart alleen afrondingsverschillen. Nummer
  de drie componenten van achtereenvolgens de X-, Y- en Z-as en de oorsprong
  van 0 tot en met 11. De indices zijn strikt oplopend. Gebruik `original`
  alleen als de teruggerekende component bitsgewijs gelijk is aan `computed`.
  Beide getallen zijn eindig en hun absolute verschil is maximaal
  `1e-9 * (1 + max(abs(computed), abs(original)))`.

## Mesh en raster

Gebruik vandaag `ifccad::geom::mesh` als enige bewerkbare geometrie. Bewaar
de vlakindeling, subdivisionLevel en creases. De indices `[0,1,2,3,0,1,4]`
kunnen zowel vlakken met vier en drie hoekpunten als vlakken met drie en
vier hoekpunten beschrijven. Alleen de indices bewaren is dus onvoldoende.

**Beoogde vervolgstap** · Breng de mesh onder in de gedeelde USD-definities
zodra die de vlakgrenzen (zoals `faceVertexCounts`), scherpe randen met hun
scherpte en de gekozen onderverdeling zonder betekenisverlies ondersteunen.
Als alleen het exacte CAD-niveau specifiek blijft, bewaar alleen die aanvulling
bij IFCCAD. Controleer vóór de overstap gemengde polygonen en de precisie van
millimeterdetails op grote wereldcoördinaten. Gebruik bij export naar
`point3f[]` zo nodig lokale punten en een translatie in dubbele precisie.
Een afgeleide driehoeksmesh voor weergave is geen tweede bewerkbare bron.

Plaats `ifccad::image` in lokale pixelruimte met `usd::xformop.transform`.
De eerste twee rijen zijn de volledige stappen langs X en Y, inclusief
schaal, spiegeling en scheefstand. Rij drie bevat het genormaliseerde
kruisproduct van die stappen. Rij vier bevat het invoegpunt linksonder.
Voor het lokale punt `(u,v,0)` geldt `origin + u × pixelX + v × pixelY`.
Pas het basispunt van een block eenmaal toe zoals bij andere plaatsingen.
Een ontbrekende matrix volgt de algemene regel voor overerving en identiteit.
Een singuliere basis of een tweede plaatsing binnen `ifccad::image` is ongeldig.
De bronverwijzing, grootte in pixels, clip en weergave blijven bij het beeld.
Clipcoördinaten blijven gemeten vanaf linksboven met halve pixelranden.

## DWG- en DXF-brongegevens

Een tekening heeft hoogstens één collectie `ifccad::preservation` met
versie 2. De tekening verwijst via een eigen child-UUID naar de collectie.
De collectie heeft een eigen child-UUID per record. De combinatie van
`sourceId` en `sourceKey` identificeert de bron binnen die collectie.
De `sourceKey` bewaart de brontekst, ook als die op een oud pad lijkt.
Navigeer via de UUID-verwijzingen.

Elk record heeft één `ifccad::preservationRecord` en na compositie precies
één inhoudsvorm. Kies een ingesloten `payload`, een `storageBacking` of de
gestructureerde [DWG-module](ifccad-preservation-dwg.ifcx). Verschillende
vormen mogen samen in dezelfde collectie voorkomen. De lezer controleert
deze regel over de attributen heen.

- Een `ifccad::opaqueEntity` houdt een eigen plaats in de tekenvolgorde
  van de layout of blockdefinitie. Verwijs met `preservationRecord` naar
  haar volledige record en met `subject` terug naar de entiteit. Gebruik
  UUID's voor de eventuele native laag en het expliciete lijnpatroon.
- Gedeelde opslag verwijst naar een aanwezig `shared` record van dezelfde
  bron. Na verwijdering van één entiteit blijft het pakket beschikbaar
  voor alle andere gebruikers. Een pakket is op zichzelf geen tekenopdracht.
- Aanvullingen gebruiken `bindings`. Bewaar de doel-UUID van een ontbrekende
  zachte afhankelijkheid in de binding of voorwaarde. Een vervanger krijgt
  een eigen UUID, ook bij behoud van de child-key. Een ontbrekende vereiste
  opslag of een verbroken wederzijdse koppeling is een structurele fout.

De gestructureerde DWG-vorm gebruikt `ifccad::preservation::dwg` met
versie 2 op het record. Bewaar XDATA en reactors afzonderlijk in
`ifccad::preservation::dwg::xdata` en `ifccad::preservation::dwg::reactors`
op datzelfde record. Een wijziging vervangt de volledige betrokken lijst.
Bewaar groepscodes en waarden als geordende stringparen met herhalingen.
Een binair `record` houdt versie, base64-gegevens en aantal handlebits bijeen.

De DWG-aanvulling wijst via de gereserveerde binding `nativeSubject` naar
het CAD-object. De Document-adapter vereist een bestaand doel voor deze
omzetting. De bindingen voor `extensionDictionary` en benoemde entries
verwijzen naar zelfstandige records zoals een dictionary of XRECORD.
Deze objecten krijgen geen geometrische plaatsing of tekenvolgorde.

Leg een benodigde bronhandle rechtstreeks op de oorspronkelijke CAD-node
vast als `ifccad::preservation::dwg::handle` met `sourceId` en de hexadecimale
`value` in hoofdletters zonder voorloopnullen. Lees dit veld vóór
blockovererving. Een verschijning of kopie krijgt de handle van de definitie
niet mee. De benoemde `handles` blijven bij de bron, bijvoorbeeld voor
LTYPE/Continuous. Controleer per bron op conflicten en ontbrekende doelen
van bekende verwijzingen zoals XDATA-code 1005. Het kunnen bewaren van
onbekende gegevens geeft geen garantie dat hergebruik in DWG of DXF na
een wijziging veilig is.

## Voorbeelden

- [Mesh, raster en preservation](../examples/ifccad-raster-preservation.ifcx)
  is een synthetische tekening uit de lokale Rust-integratie van PR 45. Zoek
  naar `B-017` en volg de binding `nativeSubject` naar de lijn. De binding naar de
  extension dictionary leidt via `Phase` naar het XRECORD met `A-02`.
  Het bestand beschrijft de koppeling met `ortho.tif`. Het beeldbestand zelf
  is geen onderdeel van dit voorbeeld.
- [Huis](../examples/ifccad-huis.ifcx) bevat 19 blockinstanties. Volg
  `inherits.block` om te zien welke geometrie ze delen.
- [Blockattributen](../examples/ifccad-blokattributen.ifcx) bevat vijf
  instanties, onder meer met spiegeling en niet-uniforme schaal. Zoek naar
  `D-101`. Deze instantie vult zelf de inhoud van `CODE` in en erft de
  teksthoogte en kleur. Een wijziging van de hoogte in de definitie werkt
  hier door. Een instantie met een eigen hoogte behoudt die waarde.

De basis is de [IFCCAD-proef met overerving](https://github.com/OpenAEC-Foundation/ifccad/tree/b5ae1988b00baa118fa9774641e103c761e37579).
De definities voor meshes, rasterbeelden en externe beeldbronnen komen uit
[wijziging 45](https://github.com/OpenAEC-Foundation/ifccad/pull/45)
op revisie `44648c82`. De nieuwe module volgt de [Document-adapter](https://github.com/HakanSeven12/opencaddocument/pull/49).
Open oudere tekeningen met het bijbehorende schema en de bijbehorende lezer.
