FROM python:3.12-slim-bookworm

ENV UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    PATH="/app/.venv/bin:${PATH}"

WORKDIR /app
RUN useradd --create-home --uid 10001 mvp01
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --all-extras
COPY configs ./configs
COPY src ./src
COPY README.md LICENSE ./
RUN mkdir -p data/registry data/provenance data/synthetic data/predictions data/temporary \
    && chown -R mvp01:mvp01 /app
USER mvp01
ENTRYPOINT ["mvp01"]
