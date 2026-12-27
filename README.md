# Chess Coach

I'm new to chess, so I'm building this to learn from my own games. It finds my worst move in each game I play on Chess.com and turns it into a puzzle. I call those moves bugs. Solving one 3 times fixes it.

This is still being built. Right now there is only a small API that says if the database is up.

```mermaid
flowchart LR
    chesscom[Chess.com] --> getter[Getter<br>every hour]
    getter --> db[(Postgres)]
    checker[Checker<br>Stockfish] <--> db
    api[API] <--> db
    page[Web page] <--> api
```

## Run it

```bash
uv sync
uv run uvicorn api:app --reload
```

Then open http://localhost:8000/health. It says which parts are working.

Run the tests with `uv run pytest`.
