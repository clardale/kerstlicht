# Kerstlicht: ontwerpsysteem (zoals het live staat)

Dit is geen nieuw ontwerp maar een beschrijving van wat er nu live staat (18 december 2026). Kerstlicht had geen ontwerp uit Claude Design: de stijl is gegroeid uit één sjabloon, `kerstlicht/static/pagina.html`, dat per pagina is gekopieerd. Elke waarde hieronder staat in de CSS van die sjablonen. Wat rommelig is, staat onder "Open".

Richting in één zin: een rustige rekenhulp in bosgroen met een gouden accent en een rode knop, zonder plaatjes, schaduwen of lettertypen van buiten.

Waar de CSS staat: in een `<style>`-blok in elk sjabloon van `kerstlicht/static/*.html` (35 bestanden). Er is geen gedeeld CSS-bestand en geen donkere stand. `rem` is 16 px (er is geen `html{font-size}`).

## 1. Lettertypen

| Rol | Lettertype | Gewichten | Reserve |
|---|---|---|---|
| Alles (koppen, tekst, knoppen, velden) | systeemletter | 400 (tekst), 500, 600 (labels), 700 (knoppen, tellers, kop in kopbalk) | `system-ui,-apple-system,Segoe UI,Roboto,sans-serif` |

- Geen webfont, geen `@font-face`, geen verbinding met Google Fonts. Alleen dit ene lettertype.
- Velden en knoppen erven met `font:inherit`.
- Getallen: Nederlandse notatie met komma (`€ 12,40`, `1,5 uur`), gezet door de scripts met `.replace(".", ",")`. Geen `tabular-nums`.

## 2. Kleuren

Variabelen in `:root` van elk sjabloon. Er is alleen een lichte stand: geen `prefers-color-scheme`, geen donker-knop. `theme-color` is `#14301f`.

| Variabele | Waarde | Gebruik |
|---|---|---|
| `--bos` | `#14301f` | kopbalk, `.groot`-blok, tweede knop (tekst en rand), links in de tekst, aangevinkte keuzeknop |
| `--rood` | `#b3262f` | hoofdknop (`button`, `.knop`), streepje onder links in `main` (`text-decoration-color`) |
| `--goud` | `#ffd166` | accent: tweede helft van het merk (`Kerst<i>licht</i>`), getal in `.groot b`, focusring, rand links van `.uitslag` |
| `--inkt` | `#1f2a24` | tekst, tekst in velden |
| `--zacht` | `#5b6a61` | inleiding (`.lead`), `.klein`, voet, `th`, doorgestreepte regel in checklist |
| `--rand` | `#d9e2db` | randen van velden, kaarten, rijen, tabellijnen |
| `--bg` | `#f3f7f4` | pagina |
| `--vlak` | `#fff` | kaart en `.rij` (alleen in `pagina.html`; elders staat `#fff` los in de regel) |
| `--sneeuw` | `#2b6cb0` | alleen kerstweer-raster: vakje met sneeuwkans (`.v2`) |
| `--vorst` | `#9cc3e6` | alleen kerstweer-raster: vorst zonder sneeuwkans (`.v1`) |
| `--zacht2` | `#e3e9e5` | alleen kerstweer-raster: zacht weer |

Losse kleuren buiten de variabelen: `#fff` (witte vlakken, 288 keer), `#fff3d1` (rij van vandaag in de zonsonderganglijst, `.vandaag td`), `#1b5e20` (reserve voor de niet-bestaande `--groen` in de samenvatting "Nog 54 soorten", alleen `pagina.html`).

Contrast: tekst `--inkt` op `--bg`, `--zacht` op `--bg` en wit op `--bos` en `--rood` zijn de paren die op de pagina's staan; er is voor dit document geen contrast gemeten.

## 3. Letterschaal en regelhoogte

Basis: `body{font:17px/1.55 ...}`.

| Naam | Grootte | Regelhoogte | Gewicht | Gebruik |
|---|---|---|---|---|
| Kop h1, telefoon | `1.65rem` (26,4 px) | 1,2 | 700 (browser) | één per pagina; marge `.2em 0 .3em` |
| Kop h1, vanaf 700 px | `2rem` (32 px) | 1,2 | 700 | `@media (min-width:700px)` |
| Tussenkop h2 | `1.2rem` (19,2 px) | erft 1,55 | 700 | marge `1.6em 0 .4em`; in `#uit` marge boven `.8em` |
| Kop in kopbalk | `1.15rem` (18,4 px) | erft | 700 | merk |
| Groot getal | `2.6rem` (41,6 px) | 1,1 | erft (vet via `<b>`) | `.groot b`, kleur `--goud` |
| Lopende tekst | 17 px | 1,55 | 400 | `p` marge `.5em 0` |
| Inleiding | 17 px | 1,55 | 400 | `.lead`, kleur `--zacht` |
| Klein | `.9rem` (14,4 px) | erft | 400 | `.klein`: aannames, bronnen, bijschriften |
| Voet | `.88rem` (14,1 px) | erft | 400 | `footer` |
| Veldlabel | 17 px | erft | 600 | `label` |
| Label in `.rij` van de rekenhulp | `.85rem` | erft | 500 | |
| Subregel in een rij | `.85rem` (`.sub`), `.82rem` (`.rij span small`) | | | kleur `--zacht` |
| Titel van een rij | `.97rem` | erft | 700 | `.rij b` in `pagina.html` |
| Legenda | `.88rem` | erft | 400 | `.legenda` |
| Tabel in keuzehulp | `.95rem` | erft | 400 | `table` in de keuzehulpen |
| Tabelkop | `.88rem` | erft | 400 | `th`, kleur `--zacht` |
| Vakje in raster | `.62rem` | erft | 400 (700 bij `.v2`) | `.raster span` |
| Uitslag | `1.3rem` | erft | 700 | `.uitslag b` |

## 4. Ruimte

Er is geen vaste schaal; de waarden die voorkomen: 4, 6, 8, 9, 10, 12, 14, 16, 18, 20, 22, 40 px en `em`-marges (`.3em`, `.4em`, `.5em`, `.6em`, `.8em`, `1em`, `1.2em`, `1.6em`).

- **Inhoud**: `main{max-width:640px;margin:0 auto;padding:20px 16px 40px}`. Zelfde breedte op telefoon en computer (er is één kolom, op een computer staat die gecentreerd). Zijmarge 16 px.
- **Voet**: `footer{max-width:640px;margin:0 auto;padding:0 16px 40px}`.
- **Kopbalk**: `padding:14px 18px`, over de volle breedte (de merkregel staat dus links tegen de rand, niet in de kolom van 640).
- **Eén breekpunt**: `@media (min-width:700px)`: h1 naar `2rem`, en het raster (kerstweer) van 10 naar 15 kolommen.
- **Tussenruimte in rijen van knoppen**: `.acties{display:flex;gap:10px;flex-wrap:wrap;margin:.8em 0}`.
- **Drie velden naast elkaar**: `.drie{grid-template-columns:1fr 1fr 1fr;gap:10px}` (uren, dagen, prijs; blijft ook op een smalle telefoon drie kolommen).
- **Hoeken**: veld en tabelvak 10 · knop 12 · keuzeknop 12 · checklistregel 12 · rij 12 · kaart en `.groot` 14 · rastervakje 5 · legendablokje 4.
- **Randen**: 1,5 px in `--rand` rond velden, kaarten en rijen; 1 px in `--rand` als lijn in tabellen. Schaduwen: geen.
- **Tikvlak**: knop `padding:12px 18px`; veld `padding:10px 12px`; checkbox in checklist 22 × 22 px. Er is geen vaste minimale hoogte van 44 px.

## 5. Onderdelen

Elk onderdeel komt in elk sjabloon opnieuw voor als losse CSS; de namen zijn dezelfde.

- **Kopbalk**: `<header><a href="/">Kerst<i>licht</i></a></header>`, in elk sjabloon. Achtergrond `--bos`, tekst wit, `<i>` is `--goud` en niet schuin. Het is alleen het merk, als link naar `/`. **Er is geen menu en geen donker-knop.** Navigatie loopt via links in de tekst en de lijst "Meer rekenhulpen".
- **Voet**: `<footer>` met één alinea: "Kerstlicht is een project van Clardale, gemaakt met AI." plus een zin die bij de pagina hoort (bron, of "geen installatieadvies"). Op de rekenhulppagina's staat er ook dat invoer alleen in de eigen browser blijft. Elke pagina met een lijst feestdagen krijgt vóór de voet het blok `seizoensblok.py` (zie "Eigen aan de site").
- **Hoofdknop**: `button` en `.knop`: `font:inherit; font-weight:700; border:0; border-radius:12px; padding:12px 18px; background:var(--rood); color:#fff`. Voor de ene handeling: "Deel deze berekening", "Deel met de familie", "Elke avond een herinnering ...".
- **Tweede knop**: `.knop.stil`: wit, tekst en rand `--bos` (1,5 px). Voor een zijstap (naar de agenda, terug naar de rekenhulp). Is een `<a>` met klasse `knop stil`.
- **Keuzeknop**: `.keuze button`: wit, rand `1.5px solid --bos`, tekst `--bos`, hoek 12, `padding:10px 14px`; `aria-pressed="true"` = `--bos` met witte tekst. Alleen in de keuzehulpen.
- **Link in de tekst**: `main a` in `--bos`, onderstreept met `--rood` en `text-underline-offset:2px` (alleen op `pagina.html`; elders kleurt de browser de link blauw, zie Open).
- **Focus**: `outline:3px solid var(--goud); outline-offset:1px` op `a`, `button`, `input`, `select` (`:focus-visible`; op `pagina.html` voor `input` ook bij muisklik).
- **Kaart**: `.kaart`: `--vlak`, rand 1,5 px `--rand`, hoek 14, `padding:6px 16px`, `margin:1em 0`. Staat om de resultaattabel in `pagina.html`. Gebruik voor een blok dat je als geheel leest.
- **Grote uitkomst**: `.groot`: `--bos`-vlak, witte tekst, gecentreerd, hoek 14, `padding:14px 16px`, `margin:1.2em 0`; het getal (`<b>`) is `2.6rem` in `--goud`. Met `aria-live="polite"`. Eén per pagina, direct boven of onder de invoer.
- **Uitslag**: `.uitslag`: wit, rand `--rand`, rand links 6 px `--goud`, hoek 12, `padding:12px 16px`; in de keuzehulpen, met `aria-live`.
- **Tabel**: in de rekenhulp (`pagina.html`): `table{width:100%;border-collapse:collapse}`, `td{padding:9px 0;border-top:1px solid var(--rand)}`, eerste regel zonder lijn, laatste kolom rechts uitgelijnd, vet, `nowrap`. In de andere sjablonen: `td,th{padding:6px 8px` (keuzehulp) of `8px 10px` (zonsondergang); `border-bottom:1px solid var(--rand)`; links uitgelijnd; `th` in `--zacht`. In de zonsondergangtabel is de rij van vandaag `.vandaag td{font-weight:700;background:#fff3d1}`.
- **Formulierveld**: `input,select`: `width:100%; font:inherit; padding:10px 12px; border:1.5px solid var(--rand); border-radius:10px; background:#fff; color:var(--inkt)`. Label erboven: `label{display:block;font-weight:600;margin:1em 0 .3em}`. Getalvelden hebben `inputmode` (`decimal` of `numeric`) en `type="number"`. In `.rij` met twee velden: `.twee{grid-template-columns:1fr 1fr;gap:10px}`. In keuzehulpen met vaste breedte: `.rij input` 9,5 em, `.rij select` 14 em, rand `--bos`.
- **Rij van een soort** (rekenhulp): `.rij` in `pagina.html`: kaart met titel, uitleg en twee velden (aantal, watt per stuk); gemaakt door het script op de pagina.
- **Checklist**: `ul.v` met `li` als witte regel (rand `--rand`, hoek 12) en een checkbox van 22 px met `accent-color:--bos`; aangevinkt is de tekst `--zacht` en doorgestreept. `.voortgang` (vet, `--bos`) toont het aantal. Op huisdieren, opbergen, veilig.
- **Lege staat**: bij de rekenhulp een tekstregel `#tip` ("Vul bij minstens één soort een aantal in.") en `€ 0,00` in `.groot`. Er is geen illustratie en geen aparte lege-staatcomponent.
- **Foutstaat**: er is geen eigen foutpagina. Een onbekend adres geeft `HTTPException(404)` in `kerstlicht/app.py`, dus de standaard JSON van FastAPI zonder kopbalk of voet (zie Open). Ongeldige invoer wordt stil naar 0 gezet (`num()` in het script).
- **Samenvatting** (`details#meer`): in `pagina.html`, klapt "Nog 54 soorten verlichting" uit; `summary` vet 600, `padding:12px 0`, cursor pointer.
- **Kerstweer-raster** (`witte-kerst.html`, `teller.html`, dezelfde CSS in 21 sjablonen): `.raster` 10 kolommen (15 vanaf 700 px), `gap:4px`, vakjes vierkant (`aspect-ratio:1`), hoek 5; `.legenda` eronder met blokjes van 14 × 14.
- **Eigen aan de site**:
  - Het getal in goud op bosgroen (`.groot`) is de handtekening: elke pagina heeft één groot getal.
  - **Feestdagenblok** (`kerstlicht/seizoensblok.py`): `<nav class="feestdagen">` met inline stijl (`max-width:640px`, `margin:24px auto 0`, `padding:0 16px`; kop `1.05rem`, lijst zonder opsommingstekens, regels met `margin:0 0 8px`). Links naar zustersites met `rel="nofollow"` en `?van=`. Staat vóór `<footer>`.
  - **Zonsondergang en agenda** (`kerstlicht/zonsondergang.py`): de tijd van de zon onder staat als tekst in `@VANDAAG@`, geen grafiek.
  - **Reclame**: er is geen advertentieruimte. Meten met Umami: `script.js` met `defer`, via `/m/` op de eigen host.

## 6. Paginasoorten

| Soort | Sjabloon | Wanneer | Aantal |
|---|---|---|---|
| Rekenhulp per soort verlichting | `pagina.html` (via `PAGINAS` in `kerstlicht/gegevens.py`, gevuld door `_pagina()` in `app.py`; tekens `@TITEL@`, `@KOP@`, `@BESCHRIJVING@`, `@SOORT@`, `@UITLEG@`, `@ANDERE@`, `@VANDAAG@`) | startpagina en elke pagina "wat kost X aan stroom" | 54 adressen |
| Rekenhulp met eigen invoer | bv. `kerstverlichting-hoeveel-meter.html`, `-kosten-per-uur`, `-op-batterijen`, `-huur-appartement`, `-adapter-stand-by`, `-dynamisch-contract`, `-warm-of-koud-wit`, `-zonnepanelen`, `-aan-als-je-weg-bent`, `lichtgordijn-stroomverbruik`, `opblaasfiguur-stroomverbruik`, `oud-naar-led-terugverdienen`, `hele-huis` | een vraag met eigen velden en één `.groot` als antwoord; `.rij` en `.twee` voor de velden | ± 13 |
| Kleine rekenhulp | `nacht-aan`, `timer-besparing`, `kerstboom-lampjes`, `snoeren-koppelen`, `wanneer-weghalen`, `teller` | één of twee velden en een `.groot` | 6 |
| Keuzehulp | `ip44-kerstverlichting`, `kerstverlichting-regen-vorst-sneeuw`, `-groep-valt-uit`, `-op-zonne-energie`, `-oud-en-nieuw`, `-slimme-stekker`, `-tot-driekoningen`, `-verlengsnoer` | kies een situatie (`.keuze`), lees de uitslag (`.uitslag`) | 8 |
| Checklist | `kerstverlichting-huisdieren`, `-opbergen`, `-veilig` | afvinken, `ul.v` en `.voortgang` | 3 |
| Tabel met data | `aan-en-uit.html` | zonsondergang per dag (`@TABEL@`, `@EERSTE@`) | 1 |
| Data-pagina met raster | `witte-kerst.html` | KNMI-gegevens, `select` voor station, `.raster` en `.legenda` | 1 |
| Handleiding met tekening | `kerstverlichting-buiten-ophangen`, `-doet-het-niet` | uitleg met `#uit`-vlak en een eigen vakjesraster `.x` | 2 |

Elke pagina is: kopbalk, `main` (h1, `.lead`, invoer, uitkomst, uitleg met h2's, link terug naar `/`), voet. Alles op een kolom van 640 px.
Niet-HTML: `/feed.xml` (Atom, `kerstlicht/feed.py`), `/kerstlicht.ics`, `/zonsondergang.ics`, `/sitemap.xml`, `/robots.txt`, `/soorten.js`.

## 7. Niet doen

- Geen webfont en geen lettertypen van buiten: de site laadt niets extra's.
- Geen nieuwe kleur buiten de tabel in "Kleuren". Rood alleen voor de hoofdknop, goud alleen voor accent en focus, bosgroen voor vlakken en tweede knop.
- Geen twee hoofdknoppen (rood) naast elkaar: één handeling telt, de rest is `.knop.stil`.
- Geen schaduw, geen verloop, geen illustratie, geen foto's: de pagina is tekst, velden en één groot getal.
- Geen kolom breder dan 640 px; geen aparte desktopindeling in `main`.
- Geen invoer naar de server sturen: wat de bezoeker invult blijft in de browser (`localStorage`, deellink met `?a_...=`). De voet zegt dat, houd het waar.
- Geen andere meting, advertenties of inbedding toevoegen zonder de skill `avg-en-cookies`: de voet belooft dat er niets wordt opgeslagen.
- Geen tekst zonder `lang="nl"` en geen punt als decimaalteken in zichtbare getallen.
- Geen nieuw sjabloon met een eigen `:root`: kopieer de variabelen uit "Kleuren".

## Open

Wat rommelig is. Dit is niet aangepast; opruimen is verfijnen.

1. **De CSS is 35 keer gekopieerd.** Er is geen gedeeld bestand. Een wijziging aan `--bos` of de kopbalk moet in 35 bestanden. De kopieën wijken ook af: drie versies van `:root` (zonder `--vlak`; met `--vlak`; met `--vlak`, `--sneeuw`, `--vorst`, `--zacht2`), en 21 sjablonen dragen raster-CSS die ze niet gebruiken.
2. **`.rij` betekent drie dingen**: een kaart met twee velden (`pagina.html`), een rij van label en veld met onderstreep (`hele-huis.html`, grid `1fr 84px`) en een flex-rij met vaste veldbreedte (keuzehulpen, rand in `--bos` in plaats van `--rand`).
3. **Twee soorten velden**: rand `--rand` (rekenhulpen) en rand `--bos` (keuzehulpen, `.rij input`).
4. **Knoppen**: hoofdknop `button` en `.knop` zijn rood, de tweede is `.knop.stil`, de keuzeknop is een derde soort; `button` zelf heeft geen klasse. Op de pagina's waar de bezoeker alleen kiest, is er geen rode knop.
5. **Links**: alleen `pagina.html` zet `main a` in `--bos` met rode streep; de andere 34 sjablonen laten de standaardblauwe link staan, dus links zien er per pagina anders uit.
6. **Grijzen en wit**: `--rand`, `--zacht`, `--zacht2`, `--bg` en `#fff` zijn alle licht groengrijs of wit; `#fff` staat 288 keer los in de regels in plaats van als `--vlak`. `#fff3d1` en `#1b5e20` zijn losse kleuren; `--groen` bestaat niet maar wordt wel gebruikt.
7. **Geen donkere stand en geen menu**: bezoekers in het donker (avond, dus precies het moment dat ze naar kerstverlichting kijken) krijgen een lichte pagina. Navigatie loopt alleen via de lijst onderaan op `pagina.html`; de keuze-, check- en datapagina's hebben alleen een link terug naar `/`.
8. **Foutstaat ontbreekt**: een onbekend adres geeft JSON in plaats van een pagina met kopbalk. Er is geen foutmelding bij een leeg of ongeldig veld.
9. **Rem en pixels door elkaar**: basis 17 px, koppen en kleine tekst in `rem` (16 px), dus `.klein` (14,4 px) is kleiner dan `.9` van de basis; vakjes in het raster zijn 9,9 px (`.62rem`).
10. **Tikvlakken**: knoppen zijn ± 50 px hoog door `padding`, maar er is geen afgedwongen 44 px; de vakjes in het raster en de checkbox van 22 px zijn kleiner.
11. **Inline stijl** staat in `seizoensblok.py` en op een paar plekken in de sjablonen (`hele-huis.html`, `witte-kerst.html`, `nacht-aan.html`).
