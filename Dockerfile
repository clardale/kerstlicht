# Het image van kerstlicht. Buildcontext = repo-root; dezelfde basisimages als de andere sites.
# `het-bedrijf-uitrol` bouwt dit uit de verse checkout van clardale/kerstlicht (main, CI groen).
FROM ghcr.io/astral-sh/uv:0.9.30-python3.12-bookworm-slim@sha256:e5b65587bce7de595f299855d7385fe7fca39b8a74baa261ba1b7147afa78e58 AS bouw
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=0
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-install-project --no-dev --no-editable
COPY kerstlicht/ kerstlicht/
RUN uv sync --locked --no-dev --no-editable

FROM python:3.12.11-slim-bookworm@sha256:519591d6871b7bc437060736b9f7456b8731f1499a57e22e6c285135ae657bf7
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PATH=/app/.venv/bin:$PATH
RUN useradd --uid 10001 --user-group --no-create-home site
WORKDIR /app
COPY --from=bouw --chown=10001:10001 /app/.venv /app/.venv
USER 10001:10001
EXPOSE 8080
CMD ["uvicorn", "--factory", "kerstlicht.app:maak_app", "--host", "0.0.0.0", "--port", "8080"]
