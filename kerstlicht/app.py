"""De server van kerstlicht: begin hier. `/gezond` is voor de healthcheck van de container."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse


def maak_app() -> FastAPI:
    app = FastAPI(title="kerstlicht", docs_url=None, redoc_url=None, openapi_url=None)

    @app.api_route("/gezond", methods=["GET", "HEAD"])
    def gezond() -> PlainTextResponse:
        return PlainTextResponse("ok")

    return app
