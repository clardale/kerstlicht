"""Vult de head van elke pagina aan voor zoekmachines en gedeelde links.

`verrijk` laat staan wat een pagina zelf al zegt en voegt alleen toe wat ontbreekt: het adres, de titel en de
afbeelding voor een gedeelde link, een kruimelpad (`BreadcrumbList`) en op de voorpagina de sitenaam
(`WebSite`). Een te lange beschrijving houdt op bij een hele zin. Een pagina met noindex of zonder canonical
blijft zoals hij is. `ZoekKop` doet dit voor elk html-antwoord met status 200.
"""

from __future__ import annotations

import json
import re
from collections.abc import Mapping
from html import escape, unescape
from urllib.parse import urlsplit

from kerstlicht.getalveld import DUIZENDPUNT

MAX_BESCHRIJVING = 160
MIN_BESCHRIJVING = 70


def _meta(kop: str, naam: str) -> str | None:
    m = re.search(
        rf'<meta (?:name|property)="{re.escape(naam)}" content="([^"]*)"', kop
    )
    return unescape(m[1]) if m else None


def _tekst(html: str) -> str:
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())


def kort(tekst: str) -> str:
    """Zoveel hele zinnen als in een zoekresultaat passen; lukt dat niet, dan de tekst zelf."""
    if len(tekst) <= MAX_BESCHRIJVING:
        return tekst
    einden = [
        m.end() for m in re.finditer(r"[.?!](?=\s)", tekst[: MAX_BESCHRIJVING + 1])
    ]
    if einden and einden[-1] >= MIN_BESCHRIJVING:
        return tekst[: einden[-1]]
    return tekst


def _ld(gegevens: dict) -> str:
    tekst = json.dumps(
        {"@context": "https://schema.org", **gegevens}, ensure_ascii=False
    )
    # `<` kan het script niet afsluiten en `@` lijkt niet op een open plaatshouder (@TITEL@).
    tekst = tekst.replace("<", r"\u003c").replace("@", r"\u0040")
    return f'<script type="application/ld+json">{tekst}</script>\n'


def _kruimels(
    basis: str, pad: str, naam: str, tussen: Mapping[str, str], start: str
) -> str:
    stappen = [(start, f"{basis}/")]
    stappen += [
        (label, basis + deel)
        for deel, label in sorted(tussen.items(), key=lambda t: len(t[0]))
        if pad.startswith(deel + "/")
    ]
    stappen.append((naam, basis + pad))
    return _ld(
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": i, "name": label, "item": adres}
                for i, (label, adres) in enumerate(stappen, 1)
            ],
        }
    )


def verrijk(
    html: str, sitenaam: str, beeld: str = "", tussen: Mapping[str, str] | None = None
) -> str:
    kop, scheiding, rest = html.partition("</head>")
    canoniek = re.search(r'<link rel="canonical" href="([^"]+)"', kop)
    titel = re.search(r"<title>(.*?)</title>", kop, re.S)
    if (
        not scheiding
        or not canoniek
        or not titel
        or "noindex" in (_meta(kop, "robots") or "")
    ):
        return html
    adres = unescape(canoniek[1])
    delen = urlsplit(adres)
    basis, pad = f"{delen.scheme}://{delen.netloc}", delen.path or "/"
    titeltekst = _tekst(titel[1])
    taal = re.search(r'<html lang="([a-z]+)', kop)
    taal = taal[1] if taal else "nl"
    beschrijving = _meta(kop, "description") or ""
    if kort(beschrijving) != beschrijving:
        lang = f'<meta name="description" content="{escape(beschrijving)}"'
        beschrijving = kort(beschrijving)
        kop = kop.replace(
            lang, f'<meta name="description" content="{escape(beschrijving)}"'
        )

    erbij = ""
    for naam, waarde in (
        ("og:title", titeltekst),
        ("og:description", beschrijving),
        ("og:type", "website"),
        ("og:url", adres),
        ("og:site_name", sitenaam),
        ("og:locale", f"{taal}_{taal.upper()}"),
        ("og:image", basis + beeld if beeld else ""),
    ):
        if waarde and _meta(kop, naam) is None:
            erbij += f'<meta property="{naam}" content="{escape(waarde)}">\n'
    if beeld:
        kop = kop.replace('<meta name="twitter:card" content="summary">', "")
        if _meta(kop, "twitter:card") is None:
            erbij += '<meta name="twitter:card" content="summary_large_image">\n'

    if pad == "/":
        if '"WebSite"' not in kop:
            erbij += _ld(
                {
                    "@type": "WebSite",
                    "name": sitenaam,
                    "url": f"{basis}/",
                    "description": beschrijving,
                    "inLanguage": taal,
                    "publisher": {
                        "@type": "Organization",
                        "name": "Clardale",
                        "url": "https://clardale.com/",
                    },
                }
            )
    elif "BreadcrumbList" not in html:
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", rest, re.S)
        naam = (_tekst(h1[1]) if h1 else "") or titeltekst
        erbij += _kruimels(basis, pad, naam, tussen or {}, sitenaam)
    if 'type="number"' in rest or "type=number" in rest:
        erbij += f"<script>{DUIZENDPUNT}</script>\n"
    return f"{kop}{erbij}</head>{rest}"


class ZoekKop:
    """ASGI-laag om de app heen; andere antwoorden dan html met status 200 gaan ongewijzigd door."""

    def __init__(
        self, app, sitenaam: str, beeld: str = "", tussen=None, namen=None, na=None
    ):
        self.app = app
        self.sitenaam, self.beeld, self.tussen = sitenaam, beeld, tussen
        self.na = na  # laatste bewerking van de html, eigen aan de site
        self.namen = (
            namen or {}
        )  # een andere sitenaam per adres, voor een app met twee sites

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        host = (
            dict(scope["headers"])
            .get(b"host", b"")
            .decode("latin-1")
            .split(":")[0]
            .lower()
        )
        sitenaam = self.namen.get(host, self.sitenaam)
        start: dict | None = None
        stukken: list[bytes] = []

        async def door(bericht) -> None:
            nonlocal start
            if bericht["type"] == "http.response.start":
                soort = dict(bericht["headers"]).get(b"content-type", b"")
                if bericht["status"] == 200 and soort.startswith(b"text/html"):
                    start = bericht
                    return
            if start is None:
                await send(bericht)
                return
            stukken.append(bericht.get("body", b""))
            if bericht.get("more_body"):
                return
            inhoud = b"".join(stukken)
            html = verrijk(inhoud.decode("utf-8"), sitenaam, self.beeld, self.tussen)
            inhoud = (self.na(html) if self.na else html).encode("utf-8")
            if inhoud:  # een HEAD-antwoord zonder inhoud houdt zijn eigen lengte
                start["headers"] = [
                    (k, v) for k, v in start["headers"] if k != b"content-length"
                ] + [(b"content-length", str(len(inhoud)).encode())]
            await send(start)
            await send({"type": "http.response.body", "body": inhoud})

        await self.app(scope, receive, door)
