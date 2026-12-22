"""De server van kerstlicht: een rekenhulp per soort kerstverlichting. Alles rekent in de browser; `/gezond` is voor de healthcheck."""

from __future__ import annotations

from datetime import date, datetime
from html import escape as html_escape
from pathlib import Path
from xml.sax.saxutils import escape

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, PlainTextResponse, Response

from kerstlicht.gegevens import PAGINAS, SOORTEN
from kerstlicht.seizoensblok import blok as feestdagenblok

from kerstlicht import feed, foutmelding, zonsondergang
from kerstlicht.zoekkop import ZoekKop

foutmelding.start()

ADRES = "https://kerstlicht.clardale.com"
STATISCH = Path(__file__).parent / "static"
UMAMI = "0966d553-9015-4c70-9e80-5f873367a3d9"
# IndexNow: de sleutel is publiek; de zoekmachine haalt `/<sleutel>.txt` op om de host te bewijzen.
INDEXNOW_SLEUTEL = "7a3dc5c9da66c74b562d48a9216734ff"
# Aanname, niet gemeten: een gangbare consumentenprijs inclusief btw. De bezoeker past hem zelf aan.
STANDAARD_PRIJS = 0.30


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


CONTACT = (
    '<a href="mailto:hallo@clardale.com?subject=Kerstlicht">Fout gezien? Mail ons</a> · '
    '<a href="https://clardale.com/privacy/" rel="nofollow">Privacy</a>'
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
    links += '<li><a href="/nacht-aan">Wat kost de hele nacht aan?</a></li>'
    links += (
        '<li><a href="/kerstboom-lampjes">Hoeveel lampjes voor een kerstboom?</a></li>'
    )
    links += (
        '<li><a href="/snoeren-koppelen">Hoeveel snoeren aan één verlengsnoer?</a></li>'
    )
    links += '<li><a href="/kerstverlichting-buiten-ophangen">Kerstverlichting buiten ophangen: wat is veilig?</a></li>'
    links += '<li><a href="/kerstverlichting-opbergen">Kerstverlichting opbergen zonder knopen</a></li>'
    links += '<li><a href="/kerstverlichting-veilig">Kerstverlichting veilig gebruiken: checklist</a></li>'
    links += '<li><a href="/kerstverlichting-huisdieren">Kerstverlichting en huisdieren: wat is veilig voor kat en hond?</a></li>'
    links += '<li><a href="/kerstverlichting-doet-het-niet">Kerstverlichting doet het niet of half: wat nu?</a></li>'
    links += '<li><a href="/hele-huis">Wat kost al je verlichting samen?</a></li>'
    links += '<li><a href="/oud-naar-led-terugverdienen">Oud snoer vervangen door led: wanneer verdien je het terug?</a></li>'
    links += '<li><a href="/kerstverlichting-zonnepanelen">Kerstverlichting en zonnepanelen: dekt de zon het?</a></li>'
    links += '<li><a href="/kerstverlichting-kosten-per-uur">Wat kost kerstverlichting per uur en per dag?</a></li>'
    links += '<li><a href="/lichtgordijn-stroomverbruik">Lichtgordijn: wat kost het aan stroom?</a></li>'
    links += '<li><a href="/kerstverlichting-huur-appartement">Kerstverlichting in een huurwoning of appartement: wat mag er?</a></li>'
    links += '<li><a href="/kerstverlichting-hoeveel-meter">Hoeveel meter lichtsnoer heb ik nodig?</a></li>'
    links += '<li><a href="/kerstverlichting-aan-als-je-weg-bent">Aan laten als je weg bent: veilig en wat kost het?</a></li>'
    links += '<li><a href="/opblaasfiguur-stroomverbruik">Opblaasfiguur: wat kost het aan stroom?</a></li>'
    links += '<li><a href="/kerstverlichting-op-batterijen">Op batterijen of stekker: wat is goedkoper?</a></li>'
    links += '<li><a href="/kerstverlichting-dynamisch-contract">Dynamisch contract: wat kost de avondpiek?</a></li>'
    links += '<li><a href="/kerstverlichting-warm-of-koud-wit">Warm wit of koud wit: welke kleur past bij jou?</a></li>'
    links += '<li><a href="/kerstverlichting-adapter-stand-by">Trekt de adapter stroom als de lampjes uit zijn?</a></li>'
    links += '<li><a href="/ip44-kerstverlichting">IP44 kerstverlichting: welke IP-klasse heb je nodig?</a></li>'
    links += '<li><a href="/kerstverlichting-regen-vorst-sneeuw">Regen, vorst en sneeuw: kan de verlichting buiten blijven?</a></li>'
    links += '<li><a href="/kerstverlichting-groep-valt-uit">Groep of aardlekschakelaar valt uit door kerstverlichting: wat nu?</a></li>'
    links += '<li><a href="/kerstverlichting-op-zonne-energie">Zonne-energie kerstverlichting: brandt het in december?</a></li>'
    links += '<li><a href="/kerstverlichting-verlengsnoer">Hoeveel kerstverlichting kan aan één verlengsnoer?</a></li>'
    links += '<li><a href="/kerstverlichting-oud-en-nieuw">Oud en nieuw: kerstverlichting aan laten of weghalen?</a></li>'
    links += '<li><a href="/kerstverlichting-tot-driekoningen">Laten branden tot Driekoningen: wat kost dat?</a></li>'
    links += '<li><a href="/kerstverlichting-slimme-stekker">Slimme stekker: loont hij voor kerstverlichting?</a></li>'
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
        "</footer>": " " + CONTACT + "</footer>",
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

    @app.get("/kaart.png")
    def kaart() -> FileResponse:
        """De afbeelding bij een gedeelde link (WhatsApp, iMessage)."""
        return FileResponse(
            Path(__file__).parent / "static" / "kaart.png",
            media_type="image/png",
            headers={"Cache-Control": "public, max-age=86400"},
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
                "nacht-aan",
                "kerstboom-lampjes",
                "snoeren-koppelen",
                "teller",
                "hele-huis",
                "oud-naar-led-terugverdienen",
                "kerstverlichting-zonnepanelen",
                "kerstverlichting-kosten-per-uur",
                "opblaasfiguur-stroomverbruik",
                "lichtgordijn-stroomverbruik",
                "kerstverlichting-op-batterijen",
                "kerstverlichting-dynamisch-contract",
                "kerstverlichting-doet-het-niet",
                "kerstverlichting-buiten-ophangen",
                "kerstverlichting-opbergen",
                "kerstverlichting-veilig",
                "kerstverlichting-huisdieren",
                "kerstverlichting-aan-als-je-weg-bent",
                "kerstverlichting-hoeveel-meter",
                "kerstverlichting-warm-of-koud-wit",
                "kerstverlichting-adapter-stand-by",
                "kerstverlichting-huur-appartement",
                "ip44-kerstverlichting",
                "kerstverlichting-regen-vorst-sneeuw",
                "kerstverlichting-tot-driekoningen",
                "kerstverlichting-oud-en-nieuw",
                "kerstverlichting-verlengsnoer",
                "kerstverlichting-op-zonne-energie",
                "kerstverlichting-groep-valt-uit",
                "kerstverlichting-slimme-stekker",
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

    @app.get("/nacht-aan")
    def nacht_aan() -> Response:
        return Response(
            (STATISCH / "nacht-aan.html").read_text(encoding="utf-8"),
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

    @app.get("/hele-huis")
    def hele_huis() -> Response:
        return Response(
            (STATISCH / "hele-huis.html").read_text(encoding="utf-8"),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/oud-naar-led-terugverdienen")
    def oud_naar_led() -> Response:
        return Response(
            (STATISCH / "oud-naar-led-terugverdienen.html").read_text(encoding="utf-8"),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-zonnepanelen")
    def zonnepanelen() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-zonnepanelen.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-kosten-per-uur")
    def kosten_per_uur() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-kosten-per-uur.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/lichtgordijn-stroomverbruik")
    def lichtgordijn() -> Response:
        return Response(
            (STATISCH / "lichtgordijn-stroomverbruik.html").read_text(encoding="utf-8"),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-aan-als-je-weg-bent")
    def aan_als_je_weg_bent() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-aan-als-je-weg-bent.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/opblaasfiguur-stroomverbruik")
    def opblaasfiguur() -> Response:
        return Response(
            (STATISCH / "opblaasfiguur-stroomverbruik.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-huur-appartement")
    def huur_appartement() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-huur-appartement.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-hoeveel-meter")
    def hoeveel_meter() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-hoeveel-meter.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-adapter-stand-by")
    def adapter_stand_by() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-adapter-stand-by.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-warm-of-koud-wit")
    def warm_of_koud_wit() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-warm-of-koud-wit.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-op-batterijen")
    def op_batterijen() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-op-batterijen.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-dynamisch-contract")
    def dynamisch_contract() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-dynamisch-contract.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-doet-het-niet")
    def doet_het_niet() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-doet-het-niet.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-buiten-ophangen")
    def buiten_ophangen() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-buiten-ophangen.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-opbergen")
    def opbergen() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-opbergen.html").read_text(encoding="utf-8"),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-huisdieren")
    def kerstverlichting_huisdieren() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-huisdieren.html").read_text(encoding="utf-8"),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-regen-vorst-sneeuw")
    def regen_vorst_sneeuw() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-regen-vorst-sneeuw.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-slimme-stekker")
    def slimme_stekker() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-slimme-stekker.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-tot-driekoningen")
    def tot_driekoningen() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-tot-driekoningen.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-groep-valt-uit")
    def groep_valt_uit() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-groep-valt-uit.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-op-zonne-energie")
    def zonne_energie() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-op-zonne-energie.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-verlengsnoer")
    def verlengsnoer() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-verlengsnoer.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-oud-en-nieuw")
    def oud_en_nieuw() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-oud-en-nieuw.html").read_text(
                encoding="utf-8"
            ),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/ip44-kerstverlichting")
    def ip44() -> Response:
        return Response(
            (STATISCH / "ip44-kerstverlichting.html").read_text(encoding="utf-8"),
            media_type="text/html; charset=utf-8",
        )

    @app.get("/kerstverlichting-veilig")
    def veilig() -> Response:
        return Response(
            (STATISCH / "kerstverlichting-veilig.html").read_text(encoding="utf-8"),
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

    # Linkcheckers en uptimemonitors sturen HEAD; zonder dit gaf elke pagina een 405.
    for route in app.routes:
        methoden = getattr(route, "methods", None)
        if methoden and "GET" in methoden:
            methoden.add("HEAD")

    app.add_middleware(ZoekKop, sitenaam="Kerstlicht", beeld="/kaart.png")
    return app
