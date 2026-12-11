"""Onverwachte fouten naar Sentry (project clardale), alleen als de container `SENTRY_DSN` heeft.

De uitrol geeft die mee uit `/etc/het-bedrijf/sentry.env`; tests en de laptop sturen nooit iets.
Het bedrijf ziet een nieuwe fout elk uur als alarm op het bord."""

from __future__ import annotations

import logging
import os


def start() -> bool:
    if not os.environ.get("SENTRY_DSN"):
        return False
    import sentry_sdk
    from sentry_sdk.integrations.logging import LoggingIntegration

    sentry_sdk.init(  # leest SENTRY_DSN en SENTRY_ENVIRONMENT zelf
        send_default_pii=False,
        include_local_variables=False,
        include_source_context=False,
        max_request_body_size="never",
        # Ook een gelogde fout (logging.error) wordt een melding, niet alleen een uitzondering.
        integrations=[LoggingIntegration(event_level=logging.ERROR)],
    )
    sentry_sdk.set_tag("onderdeel", "kerstlicht")
    return True
