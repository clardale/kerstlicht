import sentry_sdk

from kerstlicht import foutmelding


def test_zonder_dsn_niets(monkeypatch):
    monkeypatch.delenv("SENTRY_DSN", raising=False)
    assert foutmelding.start() is False


def test_met_dsn_start_sentry_echt(monkeypatch):
    # Vangt een verkeerde optie voor deze versie van sentry-sdk; er gaat niets het net op.
    monkeypatch.setenv("SENTRY_DSN", "https://abc@o1.ingest.de.sentry.io/1")
    try:
        assert foutmelding.start() is True
    finally:
        sentry_sdk.get_client().close()
        sentry_sdk.init()
