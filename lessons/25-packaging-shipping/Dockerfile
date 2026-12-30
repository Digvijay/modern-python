# Stage 1: build the environment. Nothing here reaches the final image unless it is copied.
FROM python:3.15-slim-trixie AS build
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/
ENV UV_LINK_MODE=copy UV_COMPILE_BYTECODE=1 UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
COPY . .
RUN uv sync --locked --no-dev --no-editable

# Stage 2: only Python and the finished environment, run by an ordinary user.
FROM python:3.15-slim-trixie
RUN useradd --create-home --uid 10001 app
COPY --from=build /app/.venv /app/.venv
USER app
CMD ["/app/.venv/bin/birdreport", "/data/counts.txt"]
