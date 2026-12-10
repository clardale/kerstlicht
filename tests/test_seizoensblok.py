"""De feestdagensites wijzen naar elkaar, met `?van=` voor de meting."""

from kerstlicht.seizoensblok import SITES, ZELF, blok


def test_blok_wijst_naar_de_anderen_en_niet_naar_zichzelf() -> None:
    html = blok()
    for site, _, _ in SITES:
        if site == ZELF:
            assert f"https://{site}.clardale.com" not in html
        else:
            assert f"https://{site}.clardale.com/?van={ZELF}" in html
    assert f"https://clardale.com/december/?van={ZELF}" in html


def test_blok_staat_op_de_beginpagina() -> None:
    from fastapi.testclient import TestClient

    from kerstlicht.app import maak_app

    r = TestClient(maak_app()).get("/")
    assert r.status_code == 200
    assert 'class="feestdagen"' in r.text
