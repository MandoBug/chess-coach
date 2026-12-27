FROM python:3.14-slim
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/
WORKDIR /app

# Installed before the code is copied, so a code change does not reinstall everything.
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-cache

COPY *.py ./

# Use the packages uv just installed, and print logs right away.
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
USER nobody

CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
