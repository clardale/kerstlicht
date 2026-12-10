from fastapi.testclient import TestClient

from kerstlicht.app import maak_app


def test_gezond():
    assert TestClient(maak_app()).get("/gezond").text == "ok"
