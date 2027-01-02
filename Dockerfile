FROM python:3.12-slim AS dependances
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project --no-cache

FROM python:3.12-slim
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
WORKDIR /app
COPY --from=dependances /app/.venv .venv
COPY alembic.ini ./
COPY alembic ./alembic
COPY app ./app
RUN useradd --uid 1000 --create-home api && mkdir uploads && chown api:api uploads
USER api
EXPOSE 8000

# A failed or stuck cleanup never stops the API from starting.
# One worker only: the chatbot limit is counted in the memory of the process.
# "*": the hosting platform's proxy has no fixed address.
CMD ["sh", "-c", "alembic upgrade head && { timeout 60 python -m app.scripts.nettoyer_demo || echo 'Nettoyage ignoré'; } && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1 --proxy-headers --forwarded-allow-ips='*'"]
