"""The API. This is the only way the web page can reach the data."""

from fastapi import FastAPI

import database

app = FastAPI(title="Chess Coach")


@app.get("/health")
def health():
    """Say which parts are working, so a broken one is easy to spot."""
    return {
        "api": "up",
        "database": "up" if database.is_up() else "down",
    }
