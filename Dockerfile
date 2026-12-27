# First, build the web page. Only the finished files are kept, not Node.
FROM node:26-slim AS page
WORKDIR /web
COPY web/package.json web/package-lock.json ./
RUN npm ci
COPY web ./
RUN npm test && npm run build

FROM python:3.14-slim
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/
WORKDIR /app

# The checker needs Stockfish. The other programs just ignore it.
RUN apt-get update && apt-get install -y --no-install-recommends stockfish && rm -rf /var/lib/apt/lists/*

# Installed before the code is copied, so a code change does not reinstall everything.
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-cache

COPY *.py ./
COPY --from=page /web/dist web/dist

# Use the packages uv just installed, and print logs right away.
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
USER nobody

# Stop the programs the same way Ctrl + C does, so they can finish cleanly.
STOPSIGNAL SIGINT

CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
