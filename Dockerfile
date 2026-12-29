# Stage 1: Builder
FROM python:3.13-slim-bookworm AS builder

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /uvx /bin/

COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

COPY README.md ./
COPY src/ ./src/
RUN uv sync --locked --no-dev --no-editable


# Stage 2: Runtime
FROM python:3.13-slim-bookworm AS runtime

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PATH="/app/.venv/bin:$PATH"

RUN groupadd --gid 10001 appuser && \
    useradd --uid 10001 \
    --gid appuser \
    --create-home \
    --no-log-init \
    appuser

COPY --from=builder /app/.venv /app/.venv

USER appuser

CMD ["agent-from-scratch"]