"""Blok "Meer voor de feestdagen": de seizoenssites van Clardale wijzen naar elkaar, met `?van=` zodat de doorklik meetbaar is."""

from __future__ import annotations

ZELF = "kerstlicht"
SITES = (
    ("oliebollen", "Oliebollen", "Hoeveel oliebollen per persoon en wat je inkoopt"),
    ("vuurwerk", "Vuurwerk", "Wat mag er met oud en nieuw nog"),
    ("kerstlicht", "Kerstlicht", "Wat kost je kerstverlichting aan stroom"),
    ("lootjes", "Lootjes", "Lootjes trekken, drank en kerstdiner uitrekenen"),
    ("vakantie", "Vakantie", "Hoeveel dagen nog tot de schoolvakantie"),
)


def blok(kop: str = "Meer voor de feestdagen") -> str:
    """De lijst met de andere feestdagensites en de datapagina op clardale.com."""
    regels = [
        f'<li style="margin:0 0 8px"><a href="https://{s}.clardale.com/?van={ZELF}" rel="nofollow"><b>{n}</b> {w}</a></li>'
        for s, n, w in SITES
        if s != ZELF
    ]
    regels.append(
        f'<li style="margin:0 0 8px"><a href="https://clardale.com/december/?van={ZELF}" rel="nofollow"><b>Wat moet je regelen tot 4 januari?</b> De data van oud en nieuw op een rij</a></li>'
    )
    return (
        f'<nav class="feestdagen" aria-label="{kop}" style="max-width:640px;margin:24px auto 0;padding:0 16px;font:inherit">'
        f'<h2 style="font-size:1.05rem;margin:0 0 8px">{kop}</h2>'
        f'<ul style="list-style:none;margin:0;padding:0">{"".join(regels)}</ul></nav>'
    )
