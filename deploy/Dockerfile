# --- Build Stage ---
# Install dependencies into a dedicated prefix directory so the runtime image
# stays minimal and does not need build tools or package managers like uv.
FROM python:3.14-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build

COPY pyproject.toml ./

RUN pip install --prefix=/install .

# --- Runtime Stage ---
# Clean production image containing only Python, installed packages, and app assets.
FROM python:3.14-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    HOST=0.0.0.0 \
    PORT=8000

WORKDIR /app

# Create a non-root user so the container process runs with least privilege.
RUN groupadd --system appuser && useradd --system --gid appuser --create-home appuser

COPY --from=builder /install /usr/local
COPY --chown=appuser:appuser app ./app
COPY --chown=appuser:appuser static ./static

USER appuser

EXPOSE 8000

# Execute the application entrypoint directly via Python.
CMD ["sh", "-c", "exec python -m uvicorn app.main:app --host ${HOST:-0.0.0.0} --port ${PORT:-8000}"]
