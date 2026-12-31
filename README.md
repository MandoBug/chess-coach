# Chess Coach

I'm new to chess, so I'm building this to learn from my own games. It finds my worst moves in each game I play on Chess.com and turns them into puzzles. I call those moves bugs. Solving one 3 times fixes it.

This is still being built:

- [x] A small API with its own Postgres, running on my home server
- [x] The server updates itself when I merge
- [x] Get my games from Chess.com every hour
- [x] Find my worst move in each game with Stockfish
- [x] Fix a bug on a real board
- [x] Show where in the game my mistakes and my time go

## The plan

```mermaid
flowchart LR
    chesscom[Chess.com] --> getter[Getter<br>every hour]
    lichess[Lichess] --> puzzles[Puzzles<br>once a month] --> db
    getter --> db[(Postgres)]
    checker[Checker<br>Stockfish] <--> db
    api[API] <--> db
    page[Web page] <--> api
```

- **Getter** asks Chess.com for my new games every hour and saves them once. Opening the Games page asks right away.
- **Puzzles** keeps up to 24,000 well liked puzzles near my level, picked from the 6 million that Lichess gives away for free.
- **Checker** runs Stockfish on each new game, saves what it thinks of every move, and turns my 2 worst ones into bugs. Missing a checkmate in 1 or 2 counts too, even if I still won.
- **API** is the only thing the page talks to. It sends the next bug and saves every try, right or wrong.
- **Web page** shows one bug at a time. A bug is fixed once I get it right on 3 different days. A week later it comes back once, and a wrong answer opens it again. After 3 wrong tries I can look at the answer, but then it comes back tomorrow. Once a bug is done, cards show why my old move was bad and why the good ones work, and I can play on from there. The next page has puzzles from other people's games, close to my level. The level moves after each one, and a puzzle I miss comes back 3 days later. When I'm done, cards show why each of my moves works, in case I found it for the wrong reason. The same page has Spot the danger, where I tap every piece that could be taken for free on a board from one of my own games, and short lessons: one idea on a few boards, then 5 puzzles that use it. Before a game I do a short warm-up with a few easy ones. After a game I can go back through it: a line with my chance of winning, and every move where I made a mistake, missed a chance or caught one of theirs. The last page shows my rating after every game, and where my time and my mistakes go. Two arrows at the top change how the whole app looks, and every device I use follows. The picture grows with every bug I fix.

## Choices

- **The checker is its own program.** Stockfish takes a while on each game, and the page should not have to wait for it.
- **No message queue.** Chess.com already keeps every game, so if my server is off for a day, the app can ask again.
- **Postgres instead of SQLite.** SQLite would be enough for one player. I picked Postgres to practice what teams use.
- **The page never gets the answer early.** The API checks each move and only sends the answer once I find a good one or give up.
- **A review doesn't give away an open bug.** It says what went wrong and has a button to solve it. The better move shows up after that.
- **Lessons don't change my level.** A lesson tells me what to look for, so its puzzles are easier than they look. Counting them would make my level too high.
- **The server remembers nothing in the middle of a puzzle.** The page sends all my moves so far each time, and the API checks them from the start. If the server restarts halfway, I can keep going.
- **No claims from too few games.** The page always shows the counts, but it waits for 10 games before it says where my time goes, and 50 before it says where I make the most mistakes.
- **The reasons don't use AI.** `why.py` checks what is true on the board, like a piece with nothing protecting it, so it can't make something up. `checkmate.py` goes around the king and says what stops him on every square, and the page draws arrows for it. When there is no simple reason, it says so.
- **A look is one folder.** `web/src/looks` has Block world, Cherry blossoms and Planets so far. Each folder has the colors, font, pieces, picture and how one page turns into the next. A new look is a new folder and one more name in the list.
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

To work on the page, leave that running and open a second terminal:

```bash
cd web
npm install
npm run dev
```

Run the tests with `uv run pytest`, and `npm test` inside `web`.

**On Kubernetes:**

```bash
kubectl apply -f k8s/namespace.yaml
kubectl create secret generic passwords -n chess --from-literal=POSTGRES_PASSWORD="$(openssl rand -hex 16)"
kubectl apply -k .
curl localhost:30400/health
```

## Backups

Chess.com can send my games again and Stockfish can find the bugs again, but nobody else has my tries. So every night at 3:30 the server saves everything except the Lichess puzzles to Google Drive with [rclone](https://rclone.org). It opens each backup in a spare database first, to make sure it works. If it fails 4 times in a row, I get a message on Discord.

Set it up once, on the server:

```bash
mkdir -p ~/.config/chess-coach
echo "your Discord webhook link" > ~/.config/chess-coach/discord-link
chmod 600 ~/.config/chess-coach/discord-link
sudo cp ops/*.service ops/*.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now chess-backup.timer
```

To go back to a backup. This replaces everything in the database:

```bash
kubectl exec --stdin -n chess postgres-0 -- \
  pg_restore --username chess --dbname chess --clean --if-exists --single-transaction \
  < ~/backups/chess/chess-2026-12-27.dump
```

The puzzles are not in there, so get them from Lichess again:

```bash
kubectl create job --namespace chess --from cronjob/puzzles get-puzzles
```

## License

GPL-3.0, the same as Stockfish, the Python `chess` library and the [chessground](https://github.com/lichess-org/chessground) board this is built on. The fonts are Pixelify Sans, Jersey 10, Gabarito and Fredoka, all under the Open Font License. The [Lichess puzzles](https://database.lichess.org/#puzzles) are free for anyone to use (CC0).
