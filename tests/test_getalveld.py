"""1.250 typen in een getalveld is 1250, niet 1,25 (invoerproef van 23 december 2026)."""

from fastapi.testclient import TestClient

from kerstlicht.app import maak_app


def test_script_staat_op_een_pagina_met_een_getalveld():
    html = TestClient(maak_app()).get("/timer-besparing").text
    assert "x.value=w" in html
