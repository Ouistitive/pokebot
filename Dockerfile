FROM node:22-bookworm-slim AS node

FROM ghcr.io/astral-sh/uv:python3.14-bookworm-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app:/app/src \
    PATH="/app/.venv/bin:$PATH"

COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules /usr/local/lib/node_modules

RUN ln -s /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
 && ln -s /usr/local/lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

WORKDIR /app/vendor/pokemon-showdown
COPY vendor/pokemon-showdown/package.json vendor/pokemon-showdown/package-lock.json ./
RUN npm ci --ignore-scripts

WORKDIR /app
COPY . .

RUN mkdir -p out results /app/vendor/pokemon-showdown/logs/repl

EXPOSE 8000

CMD ["python", "src/main.py"]