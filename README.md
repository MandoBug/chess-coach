# Chess Coach

I'm new to chess, so I'm building this to learn from my own games. It finds my worst move in each game I play on Chess.com and turns it into a puzzle. I call those moves bugs. Solving one 3 times fixes it.

This is still being built:

- [x] A small API with its own Postgres, running on my home server
- [x] The server updates itself when I merge
- [x] Get my games from Chess.com every hour
- [x] Find my worst move in each game with Stockfish
- [ ] Fix a bug on a real board
- [ ] Show where in the game I make the most mistakes

## The plan

```mermaid
flowchart LR
    chesscom[Chess.com] --> getter[Getter<br>every hour]
    getter --> db[(Postgres)]
    checker[Checker<br>Stockfish] <--> db
    api[API] <--> db
    page[Web page] <--> api
```

- **Getter** asks Chess.com for my new games and saves them once.
- **Checker** runs Stockfish on each new game and saves my worst move as a bug. Missing a checkmate in 1 or 2 counts too, even if I still won.
- **API** is the only thing the page talks to. It sends the next bug and saves every try, right or wrong.

## Choices

- **The checker is its own program.** Stockfish takes a while on each game, and the page should not have to wait for it.
- **No message queue.** Chess.com already keeps every game, so if my server is off for a day, the app can ask again.
- **Postgres instead of SQLite.** SQLite would be enough for one player. I picked Postgres to practice what teams use.
- **It shares a server with [Narrative Radar](https://github.com/MandoBug/narrative-radar).** Each one has its own namespace, database and memory limits, so one can't break the other.

## How a change gets to the server

1. A pull request runs the tests, builds the image and checks that it can reach a real Postgres.
2. When the code changes, `newTag` in `kustomization.yaml` has to go up too. That number is the version of the image.
3. I merge it. Argo CD sees the new number on `main` and Kubernetes starts that version.

## Run it

**On a laptop:**

```bash
uv sync
uv run uvicorn api:app --reload
```

Then open http://localhost:8000/health. It says which parts are working. The database will say `down` unless you have one running.

Run the tests with `uv run pytest`.

**On Kubernetes:**

```bash
kubectl apply -f k8s/namespace.yaml
kubectl create secret generic passwords -n chess --from-literal=POSTGRES_PASSWORD="$(openssl rand -hex 16)"
kubectl apply -k .
curl localhost:30400/health
```

## License

GPL-3.0, the same as Stockfish and the Python `chess` library this is built on.
