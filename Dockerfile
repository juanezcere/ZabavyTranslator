# -------------------------------------------------------------------
# INSTALLING STAGE.
# -------------------------------------------------------------------
FROM python:3.14-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:0.12.5 /uv /usr/local/bin/uv

WORKDIR /usr/src/app

COPY pyproject.toml uv.lock README.md ./
COPY ./src ./src

RUN uv sync --frozen --extra api --no-dev

# -------------------------------------------------------------------
# PRODUCTION STAGE.
# -------------------------------------------------------------------
FROM python:3.14-slim AS production

ENV PYTHONUNBUFFERED=1 \
    ENVIRONMENT=production \
    PATH="/usr/src/app/.venv/bin:$PATH" \
    PYTHONPATH="/usr/src/app/src"

WORKDIR /usr/src/app

RUN adduser --disabled-password --gecos "" appuser

COPY --from=builder --chown=appuser:appuser /usr/src/app/.venv /usr/src/app/.venv
COPY --from=builder --chown=appuser:appuser /usr/src/app/src /usr/src/app/src

RUN chown -R appuser:appuser /usr/src/app

USER appuser
EXPOSE 8000

CMD ["zabavytranslator", "--api", "--host", "0.0.0.0", "--port", "8000"]
