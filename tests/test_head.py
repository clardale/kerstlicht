from fastapi.testclient import TestClient

from kerstlicht.app import maak_app


def test_head_geeft_dezelfde_status_als_get_zonder_inhoud() -> None:
    klant = TestClient(maak_app())
    for pad in ["/", "/gezond"]:
        get = klant.get(pad)
        head = klant.head(pad)
        assert head.status_code == get.status_code, pad
        assert head.status_code != 405, pad
        assert head.content == b"", pad
