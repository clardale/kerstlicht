"""Links naar een ándere eigen site (clardale.com, *.clardale.com, zonsom.nl, tankschrift.nl, p2000overzicht.nl)
krijgen rel="nofollow" (Peter, 16 december 2026). Links binnen dezelfde site blijven zoals ze zijn."""

import re
from pathlib import Path

from fastapi.testclient import TestClient

ZELF = "kerstlicht.clardale.com"
EIGEN = (
    r"(?:[\w-]+\.)*(?:clardale\.com|zonsom\.nl|tankschrift\.nl|p2000overzicht\.nl)"
    r"|\{[^}]*\}\.clardale\.com"
)
HREF = re.compile(
    r"""href=(["'])https?://(""" + EIGEN + r""")(?:[/?#:][^"']*)?\1""", re.I
)
ANKER = re.compile(r"<a\b[^>]*>", re.S)
PAKKET = Path(__file__).resolve().parent.parent / "kerstlicht"


def ontbrekend(tekst: str) -> list[str]:
    """De <a>-tags naar een andere eigen site zonder nofollow."""
    uit = []
    for tag in ANKER.findall(tekst):
        h = HREF.search(tag)
        if not h or h.group(2).lower() == ZELF:
            continue
        rel = re.search(r"""rel=(["'])([^"']*)\1""", tag)
        if not rel or "nofollow" not in rel.group(2).split():
            uit.append(tag)
    return uit


def test_zelftest_keurt_voorbeeld_zonder_nofollow_af():
    assert ontbrekend('<a href="https://clardale.com/december/">x</a>')
    assert ontbrekend(
        '<a href="https://lootjes.clardale.com/" rel="noopener" target="_blank">x</a>'
    )
    assert ontbrekend('<a href="https://{s}.clardale.com/?van=x">x</a>')
    assert ontbrekend('<a href="https://p2000overzicht.nl/oud-en-nieuw">x</a>')


def test_zelftest_laat_goede_voorbeelden_door():
    assert not ontbrekend('<a href="https://clardale.com/" rel="nofollow">x</a>')
    assert not ontbrekend(
        '<a href="https://zonsom.nl/" rel="nofollow noopener" target="_blank">x</a>'
    )
    assert not ontbrekend(f'<a href="https://{ZELF}/pagina">zelf</a>')
    assert not ontbrekend('<a href="/pagina">relatief</a>')
    assert not ontbrekend('<a href="mailto:hallo@clardale.com">mail</a>')
    assert not ontbrekend('<link rel="canonical" href="https://clardale.com/">')


def test_bronbestanden_hebben_nofollow_op_links_naar_andere_eigen_sites():
    fout = []
    for pad in sorted(PAKKET.rglob("*")):
        if pad.suffix in {".py", ".html", ".js"} and pad.is_file():
            fout += [
                f"{pad.name}: {tag}"
                for tag in ontbrekend(pad.read_text(encoding="utf-8"))
            ]
    assert not fout, "\n".join(fout[:10])


def klanten_lijst():
    from kerstlicht.app import maak_app

    return [TestClient(maak_app())]


def test_gebouwde_paginas_hebben_nofollow_op_links_naar_andere_eigen_sites():
    fout, bekeken = [], 0
    for klant in klanten_lijst():
        paden = {"/"} | {
            "/" + u.split("/", 3)[3]
            for u in re.findall(r"<loc>([^<]+)</loc>", klant.get("/sitemap.xml").text)
        }
        for pad in sorted(paden):
            r = klant.get(pad)
            if r.status_code == 200 and "html" in r.headers.get("content-type", ""):
                bekeken += 1
                fout += [f"{pad}: {tag}" for tag in ontbrekend(r.text)]
    assert bekeken > 5
    assert not fout, "\n".join(fout[:10])
