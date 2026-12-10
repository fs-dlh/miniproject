# Multi-stage image — the deployment contract of the Python stack (see STACK.md)
#   stage 1 (build): installs the locked dependencies with uv, runs the tests, keeps only the runtime ones
#   stage 2 (run):   Python runs the app with that environment
#
#   docker build -t myapp .
#   docker run --rm -p 8000:8000 -v "$PWD/data:/data" myapp     # then open http://localhost:8000
#
# The contract, as build arguments (change one here, or with --build-arg, and the image follows):
#   PORT         the port the app listens on (0.0.0.0); the health check uses it too
#   TEST_CMD     the tests, run during the build: a failing test stops the deployment
#   APP_MODULE   the package started with « python -m APP_MODULE » (its __main__.py starts the server)
#   HEALTH_PATH  the page that must answer 200
#   DB_FILE      the database file inside DATA_DIR, named after the app (all the apps of one learner
#                share the same /data folder on the course server)
# DATA_DIR=/data is fixed: the course server keeps only /data across deployments.

ARG PORT=8000
ARG TEST_CMD="uv run --frozen pytest -q --cov-fail-under=87"
ARG APP_MODULE=app
ARG HEALTH_PATH=/

# ---------- stage 1: build ----------
FROM python:3.12-slim AS build
ARG TEST_CMD
COPY --from=ghcr.io/astral-sh/uv:0.9.8 /uv /bin/uv
ENV UV_LINK_MODE=copy UV_COMPILE_BYTECODE=1 UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen
COPY . .
RUN ${TEST_CMD} && uv sync --frozen --no-dev

# ---------- stage 2: run ----------
FROM python:3.12-slim
ARG SOURCE_COMMIT=unknown
ARG PORT
ARG APP_MODULE
ARG HEALTH_PATH
LABEL org.opencontainers.image.revision="${SOURCE_COMMIT}"
ENV PORT=${PORT} \
    DATA_DIR=/data \
    DB_FILE=recipebox.db \
    APP_MODULE=${APP_MODULE} \
    HEALTH_PATH=${HEALTH_PATH} \
    PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1
WORKDIR /app
COPY --from=build /app /app
RUN mkdir -p "$DATA_DIR"
EXPOSE ${PORT}
# no curl in the slim image: Python checks the page itself
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import os,urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.environ[\"PORT\"]}{os.environ[\"HEALTH_PATH\"]}', timeout=2)" || exit 1
CMD ["sh", "-c", "exec python -m \"$APP_MODULE\""]
