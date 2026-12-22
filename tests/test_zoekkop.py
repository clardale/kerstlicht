"""De head van elke pagina: adres, beeld, kruimelpad en sitenaam voor zoekmachines en gedeelde links."""

import json
import re
from html import unescape

from fastapi.testclient import TestClient

from kerstlicht.app import maak_app
from kerstlicht.zoekkop import kort, verrijk

klant = TestClient(maak_app())
PADEN = ["/", "/ledsnoer", "/teller"]

KOP = '<html lang="nl"><head><title>Titel &amp; meer</title>{}</head><body><h1>De <b>kop</b></h1></body></html>'
CANONIEK = '<link rel="canonical" href="https://x.nl{}">'


def _ld(html: str) -> list[dict]:
    blokken = re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', html, re.S
    )
    return [json.loads(b) for b in blokken]


def test_onderliggende_pagina_krijgt_adres_beeld_en_kruimelpad():
    html = verrijk(
        KOP.format(CANONIEK.format("/a/b")), "Site", "/kaart.png", {"/a": "Alle a"}
    )
    assert '<meta property="og:url" content="https://x.nl/a/b">' in html
    assert '<meta property="og:image" content="https://x.nl/kaart.png">' in html
    assert '<meta property="og:title" content="Titel &amp; meer">' in html
    (pad,) = _ld(html)
    assert [(s["name"], s["item"]) for s in pad["itemListElement"]] == [
        ("Site", "https://x.nl/"),
        ("Alle a", "https://x.nl/a"),
        ("De kop", "https://x.nl/a/b"),
    ]


def test_voorpagina_krijgt_de_sitenaam():
    (site,) = _ld(verrijk(KOP.format(CANONIEK.format("/")), "Site"))
    assert site["@type"] == "WebSite" and site["name"] == "Site"


def test_wat_er_al_staat_blijft_en_noindex_blijft_ongemoeid():
    eigen = CANONIEK.format("/a") + '<meta property="og:title" content="Eigen">'
    html = verrijk(KOP.format(eigen), "Site")
    assert html.count("og:title") == 1 and 'content="Eigen"' in html
    assert verrijk(html, "Site") == html
    dicht = KOP.format(eigen + '<meta name="robots" content="noindex">')
    assert verrijk(dicht, "Site") == dicht


def test_lange_beschrijving_houdt_op_bij_een_hele_zin():
    zin = "Een zin van ongeveer veertig tekens lang. "
    assert kort((zin * 6).strip()) == (zin * 3).strip()
    assert kort("woord " * 60) == "woord " * 60


def test_de_app_geeft_elke_pagina_een_volledige_head():
    for pad in PADEN:
        antwoord = klant.get(pad)
        assert antwoord.status_code == 200, pad
        html = antwoord.text
        assert int(antwoord.headers.get("content-length", len(antwoord.content))) > 0
        titel = re.search(r"<title>(.*?)</title>", html, re.S)
        assert titel and unescape(titel[1]).strip(), pad
        assert len(re.findall(r"<h1[ >]", html.partition("</head>")[2])) >= 1, pad
        for naam in ("og:url", "og:title", "og:description", "og:image"):
            assert html.count(f'property="{naam}"') == 1, (pad, naam)
        soorten = [b.get("@type") for b in _ld(html)]
        assert ("WebSite" if pad == "/" else "BreadcrumbList") in soorten, pad
