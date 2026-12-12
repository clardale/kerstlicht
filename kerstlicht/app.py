"""De server van kerstlicht: een rekenhulp per soort kerstverlichting. Alles rekent in de browser; `/gezond` is voor de healthcheck."""

from __future__ import annotations

from datetime import date, datetime
from html import escape as html_escape
from pathlib import Path
from xml.sax.saxutils import escape

from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse, Response

from kerstlicht.seizoensblok import blok as feestdagenblok

from kerstlicht import feed, foutmelding, zonsondergang

foutmelding.start()

ADRES = "https://kerstlicht.clardale.com"
STATISCH = Path(__file__).parent / "static"
UMAMI = "0966d553-9015-4c70-9e80-5f873367a3d9"
# IndexNow: de sleutel is publiek; de zoekmachine haalt `/<sleutel>.txt` op om de host te bewijzen.
INDEXNOW_SLEUTEL = "7a3dc5c9da66c74b562d48a9216734ff"
# Aanname, niet gemeten: een gangbare consumentenprijs inclusief btw. De bezoeker past hem zelf aan.
STANDAARD_PRIJS = 0.30


# sleutel -> (naam, typisch vermogen in watt per stuk, uitleg). Waarden zijn gangbare richtwaarden op de verpakking;
# de bezoeker leest het echte wattage af en past het aan.
SOORTEN: dict[str, tuple[str, int, str]] = {
    "ledsnoer": (
        "LED-lichtsnoer (50 tot 100 lampjes)",
        5,
        "Een gewoon led-snoer voor binnen of buiten gebruikt 3 tot 8 watt.",
    ),
    "oude-kerstverlichting": (
        "Oud snoer met gloeilampjes (100 lampjes)",
        40,
        "Een snoer met kleine gloeilampjes trekt ongeveer 40 watt, acht keer zoveel als led.",
    ),
    "lichtgordijn": (
        "LED-lichtgordijn (3 bij 3 meter)",
        15,
        "Een lichtgordijn met 300 tot 400 ledjes zit rond de 10 tot 20 watt.",
    ),
    "kerstboom": (
        "Kerstboomverlichting (led, 200 lampjes)",
        8,
        "De verlichting van een kerstboom met ledlampjes: 5 tot 10 watt.",
    ),
    "opblaasfiguur": (
        "Opblaasbare kerstman of sneeuwpop buiten",
        70,
        "Het zit niet in de lampjes maar in de ventilator, die de hele tijd blaast: 50 tot 100 watt.",
    ),
    "buitenverlichting": (
        "Buitenverlichting aan het huis (led, 20 meter)",
        20,
        "Een lichtslang of snoer langs dak en raam: 10 tot 30 watt, per meter 0,5 tot 1,5 watt.",
    ),
    "projector": (
        "Kerstprojector of laserlamp in de tuin",
        10,
        "Een lamp die sterretjes of sneeuw op de gevel projecteert: 5 tot 15 watt.",
    ),
    "kerstdorp": (
        "Verlicht kerstdorp (10 huisjes met led)",
        8,
        "Elk huisje met een ledlampje zit rond 0,5 tot 1 watt; een dorp van tien huisjes samen 5 tot 10 watt, plus soms een trafo die zelf ook iets trekt.",
    ),
    "ijspegels": (
        "IJspegelverlichting aan de dakrand (led, 10 meter)",
        12,
        "Een ijspegelsnoer van 10 meter met led zit op 8 tot 15 watt. Veel lampjes, maar alles led.",
    ),
    "raamster": (
        "Verlichte kerstster of raamdecoratie (led)",
        3,
        "Een lichtgevende kerstster of figuurtje voor het raam: 2 tot 5 watt per stuk.",
    ),
    "lichtnet": (
        "Lichtnet over struik of heg (led, 3 bij 2 meter)",
        10,
        "Een net van led-lampjes over een struik: 8 tot 15 watt, en het brandt vaak de hele avond.",
    ),
    "lichtslang": (
        "Led-lichtslang (10 meter, buiten)",
        10,
        "Een lichtslang van 10 meter met led zit op 8 tot 15 watt; een oude met gloeilampjes kan 100 watt of meer trekken.",
    ),
    "kerstkrans": (
        "Verlichte kerstkrans voor de deur (led)",
        3,
        "Een voorgelichte krans of slinger met led zit op 2 tot 5 watt, vaak via een adapter of stekker.",
    ),
    "ledkaarsen": (
        "Elektrische ledkaarsen in de vensterbank (set van 2)",
        4,
        "Een paar elektrische kaarsen voor in het raam: 2 tot 6 watt samen. Op batterijen kost het bijna niets, maar de batterijen wel.",
    ),
    "adapter": (
        "Adapter of trafo van een lichtsnoer (stand-by)",
        2,
        "Een adapter die altijd in het stopcontact zit trekt een paar watt, ook als de lampjes zelf uit zijn.",
    ),
    "slim": (
        "Slimme led-kerstverlichting met app (wifi of bluetooth)",
        6,
        "Een slim lichtsnoer of lichtgordijn met app heeft een chipje dat blijft meeluisteren: 1 tot 2 watt extra, ook als de lampjes uit zijn.",
    ),
    "lichtbollen": (
        "Lichtbollen of verlichte kerstbollen voor in de tuin (led)",
        5,
        "Een led-lichtbol of verlicht kerstbal-figuur voor buiten: 3 tot 8 watt per stuk, vaak met een eigen stekker of zonnepaneeltje.",
    ),
    "ledneon": (
        "Led-neonbord of neonslang met kersttekst",
        10,
        "Een led-neonslang of lichtgevende kersttekst trekt ongeveer 8 tot 15 watt, veel meer dan een gewoon ledsnoer.",
    ),
    "lichtfiguur": (
        "Verlicht kerstfiguur van draad (rendier, ster of sneeuwpop, led)",
        12,
        "Een lichtgevend rendier of sneeuwpop van draad met led zit op 8 tot 20 watt, afhankelijk van de grootte.",
    ),
    "buitenboom": (
        "Verlichte kerstboom buiten (led, 150 lampjes)",
        10,
        "Een kunstboom of struik buiten met 150 tot 300 ledlampjes trekt ongeveer 8 tot 20 watt.",
    ),
    "batterij": (
        "Kerstlichtjes op batterijen (led, 3 AA)",
        6,
        "Een batterijsnoer trekt weinig, maar de batterijen kosten geld: reken ongeveer 0,5 watt gelijkwaardig aan stroom plus het verbruik aan batterijen.",
    ),
    "dakrand": (
        "Lichtslinger langs de dakrand of gevel (led, 20 meter)",
        10,
        "Twintig meter ledsnoer langs de dakgoot of gevel zit op ongeveer 10 tot 20 watt.",
    ),
    "kerststal": (
        "Verlichte kerststal of kerstgroep buiten (led-spots)",
        12,
        "Een kerststal met een paar ledspots en een ster zit op ongeveer 8 tot 20 watt.",
    ),
    "deurkrans": (
        "Verlichte krans of slinger om de voordeur (led)",
        5,
        "Een krans of deurslinger met 50 tot 100 ledlampjes trekt ongeveer 3 tot 8 watt.",
    ),
    "ledstrip": (
        "LED-strip van 5 meter (usb of adapter)",
        10,
        "Een led-strip van 5 meter met kleurwissel zit op ongeveer 7 tot 15 watt, afhankelijk van de lampjes per meter.",
    ),
    "tuinpad": (
        "Padverlichting met stekker, set van 10 spots (led)",
        20,
        "Een set van 10 led-spotjes langs het tuinpad trekt samen ongeveer 10 tot 30 watt.",
    ),
    "trapslinger": (
        "Verlichte slinger langs de trap of open haard (led, 5 meter)",
        5,
        "Een groene slinger met 50 tot 100 ledlampjes langs trapleuning of schoorsteenmantel trekt ongeveer 3 tot 8 watt.",
    ),
    "etalage": (
        "Kerstverlichting in een winkelpui of etalage (led, hele pui)",
        40,
        "Een etalage met lichtgordijn, snoeren en een paar spots zit snel op 30 tot 80 watt, en brandt vaak de hele openingstijd.",
    ),
    "tuinhuis": (
        "Kerstverlichting in schuur, tuinhuis of veranda (led)",
        8,
        "Een snoer of lichtgordijn in een tuinhuis of onder de veranda trekt ongeveer 5 tot 15 watt.",
    ),
    "zonnesnoer": (
        "Lichtsnoer op zonne-energie met stekker als reserve (led)",
        4,
        "Een zonnesnoer kost niets zolang de accu vol is; hangt hij in december aan een adapter, dan is het gewoon 2 tot 6 watt.",
    ),
    "hekwerk": (
        "Lichtsnoer langs hek of schutting (led, 10 meter)",
        8,
        "Een led-snoer van 10 meter langs hek of schutting trekt ongeveer 5 tot 12 watt.",
    ),
    "kinderkamer": (
        "Lichtslinger of sterrenhemel in de kinderkamer (led)",
        3,
        "Een kleine slinger of sterrenhemel voor in de kamer trekt 2 tot 5 watt.",
    ),
    "carport": (
        "Kerstverlichting onder carport of overkapping (led)",
        12,
        "Een paar snoeren of een lichtgordijn onder een carport trekt samen ongeveer 8 tot 20 watt.",
    ),
    "schoorsteenmantel": (
        "Lichtjes op de schoorsteenmantel of vensterbank (led, batterij of stekker)",
        4,
        "Een kleine lichtketting op de mantel of in de vensterbank trekt 2 tot 6 watt.",
    ),
    "veranda": (
        "Kerstverlichting op de veranda of onder het terrasdak (led)",
        10,
        "Een paar led-snoeren of een lichtgordijn onder een veranda trekken samen ongeveer 6 tot 15 watt.",
    ),
    "voortuinheg": (
        "Lichtsnoer door de heg of struiken in de voortuin (led, 10 meter)",
        8,
        "Een led-snoer van 10 meter door een heg of struik trekt ongeveer 5 tot 12 watt.",
    ),
    "tuinboom": (
        "Verlichte boom in de tuin (led-lichtnet of snoeren)",
        20,
        "Een boom met een lichtnet of een paar snoeren trekt ongeveer 10 tot 40 watt, afhankelijk van de grootte.",
    ),
    "garagedeur": (
        "Kerstverlichting rond de garagedeur of oprit (led)",
        10,
        "Een snoer of twee rond garagedeur of oprit trekt samen ongeveer 6 tot 15 watt.",
    ),
    "woonkamer": (
        "Kerstverlichting in de woonkamer (led, boom en raamsnoeren)",
        20,
        "Een woonkamer met kerstboom, raamsnoer en een paar lichtjes op de kast trekt samen ongeveer 15 tot 30 watt.",
    ),
    "slaapkamer": (
        "Sfeerverlichting in de slaapkamer (led, 2 snoeren)",
        4,
        "Een led-snoer boven het bed of voor het raam trekt 2 tot 6 watt en brandt meestal alleen in de avond.",
    ),
    "vensterbank": (
        "Lichtjes op de vensterbank (led, 3 stuks)",
        3,
        "Een paar ledkaarsjes of een klein snoer op de vensterbank trekt samen 1 tot 5 watt.",
    ),
    "pergola": (
        "Kerstverlichting onder pergola of overkapping (led, 2 snoeren)",
        10,
        "Twee led-snoeren onder een pergola of overkapping trekken samen ongeveer 6 tot 14 watt.",
    ),
}

# slug -> (titel, kop, beschrijving, soort of "" voor het hele huis, uitleg)
PAGINAS: dict[str, tuple[str, str, str, str, str]] = {
    "": (
        "Wat kost kerstverlichting aan stroom? Reken het uit voor je hele huis",
        "Wat kost jouw kerstverlichting aan stroom?",
        "Vul in welke kerstverlichting je hebt en hoe lang hij brandt, en zie wat het per dag en per kerst kost. Led, gloeilampjes, lichtgordijn en opblaasfiguren.",
        "",
        "Zet in wat je hebt: het aantal per soort, het wattage staat meestal op het label of de verpakking. De stroomprijs is een aanname die je zelf aanpast.",
    ),
    "ledsnoer": (
        "Wat kost een LED-lichtsnoer aan stroom? Per dag en per kerst",
        "Wat kost een LED-lichtsnoer aan stroom?",
        "Een led-kerstverlichtingsnoer van 50 tot 100 lampjes kost bijna niets aan stroom. Reken uit hoeveel per dag, per maand en per kerst.",
        "ledsnoer",
        "Led is zuinig: een snoer van 5 watt dat 6 uur per dag brandt kost ongeveer 1 cent per dag. Vul het wattage van je eigen snoer in.",
    ),
    "oude-kerstverlichting": (
        "Wat kost oude kerstverlichting met gloeilampjes aan stroom?",
        "Wat kost oude kerstverlichting met gloeilampjes?",
        "Een oud snoer met gloeilampjes gebruikt ongeveer acht keer zoveel stroom als led. Reken uit wat het jou kost per kerst en wat vervangen scheelt.",
        "oude-kerstverlichting",
        "Een snoer van 100 gloeilampjes trekt rond de 40 watt. Dat is een stuk meer dan een led-snoer van 5 watt, en het wordt ook warm.",
    ),
    "lichtgordijn": (
        "Wat kost een lichtgordijn aan stroom? Kosten per dag en per kerst",
        "Wat kost een LED-lichtgordijn aan stroom?",
        "Een led-lichtgordijn van 3 bij 3 meter gebruikt zo'n 15 watt. Reken uit wat dat per dag en per kerst kost.",
        "lichtgordijn",
        "Een lichtgordijn heeft veel lampjes maar is nog steeds led. Het meeste verbruik zit in de uren dat hij aan staat, dus een timer helpt.",
    ),
    "kerstboom": (
        "Wat kost kerstboomverlichting aan stroom? Led of gloeilampjes",
        "Wat kost de verlichting van je kerstboom aan stroom?",
        "Led-verlichting voor de kerstboom kost een paar cent per week. Reken het uit voor jouw boom en het aantal uren dat hij brandt.",
        "kerstboom",
        "Een boom met 200 ledlampjes zit rond de 8 watt. Laat hem niet de hele nacht aan: een timer scheelt de helft.",
    ),
    "opblaasfiguur": (
        "Wat kost een opblaasbare kerstman aan stroom? Ventilator draait de hele dag",
        "Wat kost een opblaasbare kerstman of sneeuwpop aan stroom?",
        "Een opblaasfiguur gebruikt veel meer stroom dan lampjes, omdat de ventilator blijft blazen. Reken uit wat jouw figuur kost per kerst.",
        "opblaasfiguur",
        "De ventilator in een opblaasfiguur trekt 50 tot 100 watt, genoeg om meer te kosten dan al je lampjes samen. Een timer met 6 uur in plaats van 24 scheelt veel.",
    ),
    "buitenverlichting": (
        "Wat kost buitenverlichting met kerst aan stroom? Dak, raam en tuin",
        "Wat kost kerstverlichting buiten aan het huis?",
        "Reken uit wat een lichtslang of snoer langs je dak, raam of tuin kost, per dag en per kerst, led of niet.",
        "buitenverlichting",
        "Buiten brandt het licht vaak langer en gaat het al om vier uur aan. Vul in hoeveel uur het echt brandt.",
    ),
    "projector": (
        "Wat kost een kerstprojector of laserlamp aan stroom?",
        "Wat kost een kerstprojector of laserlamp aan stroom?",
        "Een lamp die sterretjes of sneeuw op je gevel projecteert gebruikt weinig stroom. Reken uit hoeveel per kerst.",
        "projector",
        "Een projector van 10 watt die 6 uur per dag brandt kost ongeveer 2 cent per dag. Veel minder dan een opblaasfiguur.",
    ),
    "kerstdorp": (
        "Wat kost een verlicht kerstdorp aan stroom? Per dag en per kerst",
        "Wat kost een verlicht kerstdorp aan stroom?",
        "Een kerstdorp met verlichte huisjes en treintje gebruikt weinig stroom, maar staat vaak wekenlang aan. Reken uit wat het kost per kerst.",
        "kerstdorp",
        "Tien ledhuisjes samen zitten rond de 8 watt. Brandt het dorp 10 uur per dag, dan is dat per kerst nog geen twee euro; de trafo kan iets bijtellen.",
    ),
    "ijspegels": (
        "Wat kost ijspegelverlichting aan stroom? Dakrand per dag en per kerst",
        "Wat kost ijspegelverlichting aan de dakrand?",
        "IJspegelverlichting hangt vaak langs de hele dakrand en brandt de hele avond. Reken uit wat 10 meter led kost per dag en per kerst.",
        "ijspegels",
        "Een ijspegelsnoer van 10 meter met led zit rond 12 watt. Buiten brandt het vaak vanaf vier uur, dus vul de echte uren in.",
    ),
    "raamster": (
        "Wat kost een verlichte kerstster in het raam aan stroom?",
        "Wat kost een verlichte kerstster of raamdecoratie?",
        "Een lichtgevende kerstster of ledfiguurtje voor het raam kost per stuk bijna niets. Reken uit wat jouw raam kost per kerst.",
        "raamster",
        "Een ster van 3 watt die 6 uur per dag brandt kost ongeveer een halve cent per dag. Pas aantal en uren aan voor je eigen raam.",
    ),
    "lichtnet": (
        "Wat kost een lichtnet over de struik aan stroom? Led, per kerst",
        "Wat kost een lichtnet over een struik of heg?",
        "Een led-lichtnet over struik of heg brandt buiten vaak de hele avond. Reken uit wat het per dag en per kerst kost.",
        "lichtnet",
        "Een net van 3 bij 2 meter zit rond 10 watt. Het is led, dus vooral de uren tellen; een timer die om 22 uur uitzet scheelt veel.",
    ),
    "lichtslang": (
        "Wat kost een lichtslang buiten aan stroom? Led per dag en per kerst",
        "Wat kost een lichtslang buiten aan stroom?",
        "Een lichtslang langs oprit, tuinpad of terras brandt vaak de hele avond. Reken uit wat 10 meter led kost, en wat een oude slang kost.",
        "lichtslang",
        "Een ledslang van 10 meter zit rond 10 watt. Is de slang ouder en heeft hij gloeilampjes, vul dan 100 watt of meer in: dat scheelt een factor tien.",
    ),
    "kerstkrans": (
        "Wat kost een verlichte kerstkrans aan stroom? Per dag en per kerst",
        "Wat kost een verlichte kerstkrans of deurslinger?",
        "Een voorgelichte krans voor de voordeur brandt vaak de hele avond. Reken uit wat dat per kerst kost.",
        "kerstkrans",
        "Een ledkrans van 3 watt die 8 uur per dag brandt, kost per kerst minder dan een euro. Pas uren en stroomprijs aan.",
    ),
    "ledkaarsen": (
        "Wat kosten elektrische ledkaarsen aan stroom? Vensterbank, per kerst",
        "Wat kosten elektrische ledkaarsen in het raam?",
        "Elektrische kaarsen in de vensterbank zijn zuinig, maar ze staan vaak weken aan. Reken uit wat een set per kerst kost.",
        "ledkaarsen",
        "Twee kaarsen van samen 4 watt die elke avond 6 uur branden, kosten per kerst een paar tientjes cent. Op batterijen? Reken ook de batterijen mee.",
    ),
    "adapter": (
        "Wat kost de adapter van je kerstverlichting aan stroom? Stand-by",
        "Wat kost de adapter van je lichtsnoer aan stroom?",
        "Een adapter die in het stopcontact blijft zitten, trekt ook stroom als de lampjes uit zijn. Reken uit wat dat in december en in het hele jaar kost.",
        "adapter",
        "Zet de uren hoog (24) als de adapter altijd in het stopcontact zit. Zo zie je wat stand-by kost, en waarom een schakelaar of timer loont.",
    ),
    "slimme-kerstverlichting": (
        "Wat kost slimme kerstverlichting met app aan stroom? Stand-by",
        "Wat kost slimme kerstverlichting met app aan stroom?",
        "Slimme led-verlichting met wifi of bluetooth trekt ook stroom als de lampjes uit zijn. Reken uit wat dat in december kost, naast een gewoon lichtsnoer.",
        "slim",
        "Zet de uren op 24 als het snoer altijd aan het stopcontact zit: het chipje blijft wakker. Een timer in de app zet de lampjes uit, maar niet het chipje.",
    ),
    "lichtbollen": (
        "Wat kosten led-lichtbollen in de tuin aan stroom? Per dag en per kerst",
        "Wat kosten lichtbollen in de tuin aan stroom?",
        "Led-lichtbollen of verlichte kerstfiguren in de tuin kosten per stuk weinig, maar met tien stuks tel je het toch. Reken uit wat het per kerst kost.",
        "lichtbollen",
        "Vul het aantal bollen in dat je neerzet. Op een zonnepaneeltje kost het niets, aan een stekker een paar cent per bol per kerst.",
    ),
    "led-neon-kerst": (
        "Wat kost een led-neonbord met kersttekst aan stroom? Per dag en per kerst",
        "Wat kost een led-neonbord voor kerst aan stroom?",
        "Een led-neonbord of neonslang met kersttekst ziet er mooi uit, maar trekt meer dan een lichtsnoer. Reken uit wat het per dag en per kerst kost.",
        "ledneon",
        "Neon staat vaak lang aan, zeker in de woonkamer. Zet de uren op wat jij echt aan hebt en kijk wat een uur minder scheelt.",
    ),
    "verlicht-kerstfiguur": (
        "Wat kost een verlicht rendier of kerstfiguur in de tuin aan stroom?",
        "Wat kost een verlicht rendier of kerstfiguur aan stroom?",
        "Een lichtgevend rendier, ster of sneeuwpop van draad met led kost per stuk een paar cent per avond. Met een hele tuin vol loopt het op: reken het uit.",
        "lichtfiguur",
        "Vul het aantal figuren in dat je neerzet. Een timer of schemerschakelaar voorkomt dat ze de hele nacht branden.",
    ),
    "kerstverlichting-balkon": (
        "Wat kost kerstverlichting op het balkon aan stroom? Per dag en per kerst",
        "Wat kost kerstverlichting op je balkon aan stroom?",
        "Een lichtslang langs de balustrade of een snoer om de plantenbak: reken uit wat je balkon per dag en per kerst aan stroom kost.",
        "lichtslang",
        "Balkonverlichting brandt vaak elke avond tot laat. Zet de uren op wat jij echt aan hebt, en kijk wat een timer scheelt.",
    ),
    "kerstverlichting-raam": (
        "Wat kost kerstverlichting in het raam aan stroom? Sterren en figuren",
        "Wat kost kerstverlichting in je raam aan stroom?",
        "Lichtsterren, figuurtjes en een lichtsnoer in de vensterbank: elk een paar watt, samen toch een paar euro. Reken uit wat jouw ramen kosten.",
        "raamster",
        "Tel alle ramen mee waar iets brandt. Een raam met één ster is bijna gratis, een hele straatkant vol loopt op.",
    ),
    "kerstboom-buiten": (
        "Wat kost een verlichte kerstboom buiten aan stroom?",
        "Wat kost een verlichte kerstboom in de tuin aan stroom?",
        "Een boom met honderden ledlampjes buiten kost per avond weinig. Reken uit wat het per dag en per kerst is.",
        "buitenboom",
        "Vul het aantal bomen of struiken in dat je verlicht en zet de uren op wat je echt aan hebt.",
    ),
    "kerstlichtjes-op-batterij": (
        "Wat kosten kerstlichtjes op batterijen? Stroom en batterijen",
        "Wat kosten kerstlichtjes op batterijen?",
        "Batterijlichtjes lijken gratis, maar elke set vraagt nieuwe batterijen. Reken uit wat dat in december kost.",
        "batterij",
        "Vul het aantal sets in dat je ophangt. Met oplaadbare batterijen of een adapter ben je goedkoper uit.",
    ),
    "kerstverlichting-dakrand": (
        "Wat kost kerstverlichting langs de dakrand of gevel aan stroom?",
        "Wat kost een lichtslinger langs de dakrand aan stroom?",
        "Een lange lichtslinger langs dakgoot of gevel is een van de grotere verbruikers van een kersthuis. Reken uit wat het kost.",
        "dakrand",
        "Vul het aantal slingers van twintig meter in en kijk wat een uur minder per avond scheelt.",
    ),
    "kerststal-buiten": (
        "Wat kost een verlichte kerststal buiten aan stroom?",
        "Wat kost een verlichte kerststal in de tuin aan stroom?",
        "Een kerststal met ledspots en een ster is zuinig. Reken uit wat het per avond en per kerst kost.",
        "kerststal",
        "Vul het aantal stallen of spots in en zet de uren op wat je echt aan hebt.",
    ),
    "kerstkrans-voordeur": (
        "Wat kost een verlichte kerstkrans op de voordeur aan stroom?",
        "Wat kost een verlichte krans op de voordeur aan stroom?",
        "Een krans met ledlampjes lijkt niets te kosten en dat klopt bijna. Reken uit hoeveel precies, per dag en per kerst.",
        "deurkrans",
        "Vul het aantal kransen of slingers in. Op een timer is de krans alleen aan als je thuis bent.",
    ),
    "kerstverlichting-zonne-energie": (
        "Kerstverlichting op zonne-energie: wat kost het echt?",
        "Wat kost kerstverlichting op zonne-energie?",
        "In december geeft de zon weinig. Reken uit wat een zonnesnoer kost als hij toch aan de stekker moet.",
        "zonnesnoer",
        "Vul het aantal snoeren in dat je aan de adapter hangt. Zonder adapter kost het niets, maar brandt hij kort.",
    ),
    "kerstverlichting-ledstrip": (
        "Wat kost een LED-strip met kerstverlichting aan stroom?",
        "Wat kost een LED-strip rond je raam of tv aan stroom?",
        "Een led-strip lijkt een gadget maar staat vaak uren aan. Reken uit wat hij per avond en per kerst kost.",
        "ledstrip",
        "Een strip van 5 meter met kleurwissel gebruikt zo'n 10 watt. Staat hij ook overdag aan, vul dan meer uren in.",
    ),
    "kerstverlichting-tuinpad": (
        "Wat kost kerstverlichting langs het tuinpad aan stroom?",
        "Wat kost verlichting langs je tuinpad of oprit aan stroom?",
        "Padverlichting met stekker staat vaak de hele avond aan. Reken uit wat een set spots per avond en per kerst kost.",
        "tuinpad",
        "Vul het aantal sets in. Met een schemerschakelaar of timer brandt hij alleen als het donker is.",
    ),
    "kerstverlichting-trap": (
        "Wat kost een kerstslinger langs de trap of haard aan stroom?",
        "Wat kost een verlichte slinger langs de trap of open haard?",
        "Een slinger langs trap of schoorsteenmantel brandt vaak de hele avond. Reken uit wat hij per avond en per kerst kost.",
        "trapslinger",
        "Vul het aantal slingers in. Led zit rond 5 watt; een oude slinger met gloeilampjes is een factor tien duurder.",
    ),
    "kerstverlichting-winkel": (
        "Wat kost kerstverlichting in een winkel of etalage aan stroom?",
        "Wat kost kerstverlichting in je winkelpui of etalage?",
        "Een etalage brandt de hele openingstijd en vaak ook 's avonds. Reken uit wat je kerstpui kost per dag en per kerst, voor de winkel of praktijk.",
        "etalage",
        "Zet de uren op openingstijd plus de avond dat de pui aanblijft. Een timer die om 22 uur uitzet is de snelste besparing.",
    ),
    "kerstverlichting-tuinhuis": (
        "Wat kost kerstverlichting in het tuinhuis of onder de veranda?",
        "Wat kost kerstverlichting in schuur, tuinhuis of veranda?",
        "Een gezellig tuinhuis met lichtjes lijkt niets te kosten. Reken uit wat het per avond en per kerst is.",
        "tuinhuis",
        "Vul het aantal snoeren in. Brandt het alleen als je er zit, zet de uren dan laag.",
    ),
    "kerstverlichting-hek": (
        "Wat kost kerstverlichting langs het hek of de schutting aan stroom?",
        "Wat kost een lichtsnoer langs hek of schutting?",
        "Een snoer langs de schutting brandt vaak elke avond. Reken uit wat het per avond en per kerst kost.",
        "hekwerk",
        "Vul het aantal snoeren in. Een snoer van 10 meter in led zit rond 8 watt.",
    ),
    "kerstverlichting-kinderkamer": (
        "Wat kost een lichtslinger in de kinderkamer aan stroom?",
        "Wat kost een lichtslinger of sterrenhemel in de kinderkamer?",
        "Een nachtlampje-achtig slingertje brandt vaak de hele nacht. Reken uit wat dat per nacht en per kerst kost.",
        "kinderkamer",
        "Zet de uren op de nacht, bijvoorbeeld 10. Led kost dan nog steeds maar centen.",
    ),
    "kerstverlichting-carport": (
        "Wat kost kerstverlichting onder de carport of overkapping aan stroom?",
        "Wat kost kerstverlichting onder carport of overkapping?",
        "Een lichtgordijn of snoeren onder de carport zijn snel een paar watt per meter. Reken uit wat het per avond kost.",
        "carport",
        "Vul het aantal snoeren in. Met een schemerschakelaar brandt het alleen als het donker is.",
    ),
    "kerstverlichting-schoorsteenmantel": (
        "Wat kosten lichtjes op de schoorsteenmantel of vensterbank aan stroom?",
        "Wat kosten lichtjes op de mantel of in de vensterbank?",
        "Een kleine ketting op de schoorsteenmantel of in het raam staat vaak de hele dag aan. Reken uit wat dat kost.",
        "schoorsteenmantel",
        "Vul het aantal kettingen in. Op batterij kost het geen stroom, maar wel batterijen.",
    ),
    "kerstverlichting-veranda": (
        "Wat kost kerstverlichting op de veranda of onder het terrasdak aan stroom?",
        "Wat kost kerstverlichting op de veranda?",
        "Onder een veranda brandt het licht vaak elke avond, ook als je er zit. Reken uit wat het per avond en per kerst kost.",
        "veranda",
        "Vul het aantal snoeren in. Zit je er elke avond, reken dan met 5 tot 6 uur.",
    ),
    "kerstverlichting-voortuin-heg": (
        "Wat kost een lichtsnoer door de heg of struiken in de voortuin aan stroom?",
        "Wat kost een lichtsnoer door de heg in de voortuin?",
        "Een snoer door de voortuinheg is vanaf de straat te zien. Reken uit wat het per avond en per kerst kost.",
        "voortuinheg",
        "Vul het aantal snoeren in. Een snoer van 10 meter in led zit rond 8 watt.",
    ),
    "kerstverlichting-boom-in-de-tuin": (
        "Wat kost een verlichte boom in de tuin aan stroom?",
        "Wat kost een verlichte boom in de tuin?",
        "Een boom met lichtnet of snoeren trekt meer dan een kerstboom binnen. Reken uit wat het per avond en per kerst kost.",
        "tuinboom",
        "Een grote boom heeft al snel twee tot drie snoeren nodig; vul dat aantal in.",
    ),
    "kerstverlichting-garagedeur": (
        "Wat kost kerstverlichting rond de garagedeur of oprit aan stroom?",
        "Wat kost kerstverlichting rond de garagedeur of oprit?",
        "Licht langs de oprit brandt meestal van schemer tot bedtijd. Reken uit wat dat per avond en per kerst kost.",
        "garagedeur",
        "Vul het aantal snoeren in. Met een schemerschakelaar brandt het alleen als het donker is.",
    ),
    "kerstverlichting-woonkamer": (
        "Wat kost kerstverlichting in de woonkamer aan stroom?",
        "Wat kost kerstverlichting in de woonkamer?",
        "Boom, raamsnoer en lichtjes op de kast: reken uit wat het samen per avond en per kerst kost.",
        "woonkamer",
        "Tel alles op wat in de kamer brandt; led kost per snoer maar een paar cent per avond.",
    ),
    "kerstverlichting-slaapkamer": (
        "Wat kost kerstverlichting in de slaapkamer aan stroom?",
        "Wat kost kerstverlichting in de slaapkamer?",
        "Een snoer boven het bed brandt vaak tot het slapen gaan. Reken uit wat dat per avond en per kerst kost.",
        "slaapkamer",
        "Led-snoeren in de slaapkamer kosten bijna niets; vul in hoeveel uur je ze laat branden.",
    ),
    "kerstverlichting-vensterbank": (
        "Wat kosten lichtjes op de vensterbank aan stroom?",
        "Wat kosten lichtjes op de vensterbank?",
        "Ledkaarsjes en een klein snoer in het raam: reken uit wat ze per avond en per kerst kosten.",
        "vensterbank",
        "Een paar ledlichtjes zijn goedkoop; vul het aantal en de uren in.",
    ),
    "kerstverlichting-pergola": (
        "Wat kost kerstverlichting onder de pergola of overkapping aan stroom?",
        "Wat kost kerstverlichting onder de pergola of overkapping?",
        "Snoeren onder een overkapping branden vaak de hele avond. Reken uit wat dat per avond en per kerst kost.",
        "pergola",
        "Vul het aantal snoeren in; met een schemerschakelaar brandt het alleen als het donker is.",
    ),
    "led-of-gloeilamp": (
        "Kerstverlichting: led of gloeilampjes, wat scheelt het in euro's?",
        "Led of gloeilampjes: wat scheelt het in euro's?",
        "Zet je oude gloeilampjes naast led en zie wat vervangen per kerst bespaart. Met jouw eigen uren en stroomprijs.",
        "vergelijk",
        "Zelfde snoer, zelfde uren, andere lampjes: het verschil zie je hieronder. Een led-snoer verdient zichzelf in een paar jaar terug.",
    ),
}

ICS = (
    "BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Clardale//Kerstlicht//NL\r\n"
    "CALSCALE:GREGORIAN\r\nX-WR-CALNAME:Kerstverlichting op tijd uit\r\n"
    "BEGIN:VEVENT\r\nUID:kerstlicht-timer-1@clardale.com\r\nDTSTAMP:20261210T120000Z\r\n"
    "DTSTART;VALUE=DATE:20261211\r\nDURATION:P1D\r\n"
    "SUMMARY:Kerstverlichting op een timer zetten\r\n"
    f"DESCRIPTION:Een timer van 6 uur in plaats van de hele dag scheelt de helft aan stroom. {ADRES}/\r\n"
    "END:VEVENT\r\n"
    "BEGIN:VEVENT\r\nUID:kerstlicht-uit-1@clardale.com\r\nDTSTAMP:20261210T120000Z\r\n"
    "DTSTART;VALUE=DATE:20270106\r\nDURATION:P1D\r\n"
    "SUMMARY:Kerstverlichting uit en opruimen\r\n"
    f"DESCRIPTION:Driekoningen: de kerstperiode is voorbij. Stekker eruit scheelt stroom. {ADRES}/\r\n"
    "BEGIN:VALARM\r\nACTION:DISPLAY\r\nDESCRIPTION:Kerstverlichting uit\r\nTRIGGER:-PT12H\r\nEND:VALARM\r\n"
    "END:VEVENT\r\nEND:VCALENDAR\r\n"
)


def aftelregel(dag: date) -> str:
    """Dagelijkse terugkomreden: hoeveel dagen nog tot kerst, of tot Driekoningen als het kerst is geweest."""
    if dag.month == 1 and dag.day == 6:
        return (
            "Vandaag is het Driekoningen: de verlichting mag uit en de stekker eruit."
        )
    if dag.month == 12 and dag.day == 31:
        return "Vandaag is het oud en nieuw: een timer van 6 uur scheelt de helft aan stroom."
    if dag.month == 1 and dag.day < 6:
        return f"Nog {6 - dag.day} dagen tot Driekoningen, dan mag de verlichting uit."
    kerst = date(dag.year, 12, 25)
    n = (kerst - dag).days
    if n > 1:
        return f"Nog {n} dagen tot eerste kerstdag."
    if n == 1:
        return "Morgen is het eerste kerstdag."
    if n == 0:
        return "Vandaag is het eerste kerstdag."
    rest = (date(dag.year + 1, 1, 6) - dag).days
    if 0 < rest <= 12:
        return f"Nog {rest} dagen tot Driekoningen, dan mag de verlichting uit."
    return ""


def _pagina(slug: str) -> str:
    titel, kop, beschrijving, soort, uitleg = PAGINAS[slug]
    canoniek = f"{ADRES}/{slug}" if slug else f"{ADRES}/"
    links = "".join(
        f'<li><a href="/{s}">{html_escape(k)}</a></li>'
        for s, (_, k, _, _, _) in PAGINAS.items()
        if s != slug
    )
    links += '<li><a href="/aan-en-uit">Hoe laat zet je je verlichting aan?</a></li>'
    links += (
        '<li><a href="/wanneer-weghalen">Wanneer haal je de verlichting weg?</a></li>'
    )
    links += '<li><a href="/timer-besparing">Wat bespaart een timer?</a></li>'
    links += (
        '<li><a href="/kerstboom-lampjes">Hoeveel lampjes voor een kerstboom?</a></li>'
    )
    links += (
        '<li><a href="/snoeren-koppelen">Hoeveel snoeren aan één verlengsnoer?</a></li>'
    )
    links += '<li><a href="/teller">Kerstlichtteller: wat heeft het al gekost?</a></li>'
    html = (STATISCH / "pagina.html").read_text(encoding="utf-8")
    vandaag = datetime.now(zonsondergang.AMSTERDAM)
    ondergang = zonsondergang.zonsondergang(vandaag.date())
    vandaag_tekst = (
        f"{aftelregel(vandaag.date())} "
        f"Vandaag gaat de zon onder om {ondergang:%H:%M}: pas dan hoeft je verlichting aan. "
        '<a href="/aan-en-uit">Zonsondergang per dag</a>'
    )
    vervangingen = {
        "@VANDAAG@": vandaag_tekst,
        "@UMAMI@": UMAMI,
        "@TITEL@": html_escape(titel),
        "@KOP@": html_escape(kop),
        "@BESCHRIJVING@": html_escape(beschrijving, quote=True),
        "@CANONIEK@": canoniek,
        "@SOORT@": soort,
        "@UITLEG@": html_escape(uitleg),
        "@ANDERE@": links,
        "<footer>": feestdagenblok() + "<footer>",
    }
    for sleutel, waarde in vervangingen.items():
        html = html.replace(sleutel, waarde)
    return html


def maak_app() -> FastAPI:
    app = FastAPI(title="kerstlicht", docs_url=None, redoc_url=None, openapi_url=None)

    @app.api_route("/gezond", methods=["GET", "HEAD"])
    def gezond() -> PlainTextResponse:
        return PlainTextResponse("ok")

    @app.get("/")
    def start() -> Response:
        return Response(_pagina(""), media_type="text/html; charset=utf-8")

    @app.get("/soorten.js")
    def soorten_js() -> Response:
        data = ",".join(
            f'"{s}":{{"naam":"{naam}","watt":{watt},"uitleg":"{uitleg}"}}'
            for s, (naam, watt, uitleg) in SOORTEN.items()
        )
        return Response(f"window.SOORTEN={{{data}}};\n", media_type="text/javascript")

    @app.get("/kerstlicht.ics")
    def ics() -> Response:
        return Response(ICS, media_type="text/calendar; charset=utf-8")

    @app.get("/zonsondergang.ics")
    def zonsondergang_ics() -> Response:
        vandaag = datetime.now(zonsondergang.AMSTERDAM).date()
        return Response(
            zonsondergang.agenda(vandaag), media_type="text/calendar; charset=utf-8"
        )

    @app.get("/feed.xml")
    def atomfeed() -> Response:
        xml = feed.feed(datetime.now(zonsondergang.AMSTERDAM))
        return Response(xml, media_type="application/atom+xml; charset=utf-8")

    @app.get(f"/{INDEXNOW_SLEUTEL}.txt", response_class=PlainTextResponse)
    def indexnow() -> str:
        return INDEXNOW_SLEUTEL + "\n"

    @app.get("/robots.txt")
    def robots() -> PlainTextResponse:
        return PlainTextResponse(
            f"User-agent: *\nAllow: /\nSitemap: {ADRES}/sitemap.xml\n"
        )

    @app.get("/sitemap.xml")
    def sitemap() -> Response:
        urls = "".join(
            f"<url><loc>{escape(ADRES)}/{slug}</loc></url>"
            for slug in [
                *PAGINAS,
                "witte-kerst",
                "aan-en-uit",
                "wanneer-weghalen",
                "timer-besparing",
                "kerstboom-lampjes",
                "snoeren-koppelen",
                "teller",
            ]
        )
        xml = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n'
        )
        return Response(xml, media_type="application/xml")

    @app.get("/witte-kerst")
    def witte_kerst() -> Response:
        return Response(
            (STATISCH / "witte-kerst.html").read_text(encoding="utf-8"),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/wanneer-weghalen")
    def wanneer_weghalen() -> Response:
        return Response(
            (STATISCH / "wanneer-weghalen.html").read_text(encoding="utf-8"),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/timer-besparing")
    def timer_besparing() -> Response:
        return Response(
            (STATISCH / "timer-besparing.html").read_text(encoding="utf-8"),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstboom-lampjes")
    def kerstboom_lampjes() -> Response:
        return Response(
            (STATISCH / "kerstboom-lampjes.html").read_text(encoding="utf-8"),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/snoeren-koppelen")
    def snoeren_koppelen() -> Response:
        return Response(
            (STATISCH / "snoeren-koppelen.html").read_text(encoding="utf-8"),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/teller")
    def teller() -> Response:
        return Response(
            (STATISCH / "teller.html").read_text(encoding="utf-8"),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/aan-en-uit")
    def aan_en_uit() -> Response:
        vandaag = datetime.now(zonsondergang.AMSTERDAM).date()
        html = (STATISCH / "aan-en-uit.html").read_text(encoding="utf-8")
        titel = "Hoe laat zet je je kerstverlichting aan? Zonsondergang per dag"
        beschrijving = "Zonsondergang per dag tot Driekoningen, zodat je timer pas aangaat als het donker wordt. Scheelt stroom."
        for sleutel, waarde in {
            "@TITEL@": titel,
            "@BESCHRIJVING@": beschrijving,
            "@EERSTE@": zonsondergang.eerste_tijd(vandaag),
            "@TABEL@": zonsondergang.tabel(vandaag),
        }.items():
            html = html.replace(sleutel, waarde)
        return Response(html, media_type="text/html; charset=utf-8")

    @app.get("/{slug}")
    def pagina(slug: str) -> Response:
        if not slug or slug not in PAGINAS:
            raise HTTPException(status_code=404)
        return Response(_pagina(slug), media_type="text/html; charset=utf-8")

    return app
