"""Find my bugs. Takes one waiting game at a time and goes through it with Stockfish."""

import io
import os
import time
from dataclasses import dataclass

import chess
import chess.engine
import chess.pgn

import database
import rules
from bugs import moves_around
from player import PLAYER

STOCKFISH = os.environ.get("STOCKFISH", "/usr/games/stockfish")

# How far ahead Stockfish looks. Higher is slower and a little smarter.
DEPTH = chess.engine.Limit(depth=16)
NAP = 30


def main():
    with database.connect() as db:
        database.create_tables(db)
    with chess.engine.SimpleEngine.popen_uci(STOCKFISH) as stockfish:
        try:
            while True:
                # New games come first. Looking further into old bugs can wait.
                if not check_next_game(stockfish) and not look_into_next_bug(stockfish):
                    time.sleep(NAP)
        except KeyboardInterrupt:
            print("stopping")


def check_next_game(stockfish):
    """Check one game from start to end. Return False if none were waiting."""
    with database.connect() as db:
        game = take_next_game(db)
    if game is None:
        return False

    url, white, pgn = game
    started = time.monotonic()
    turns = go_through(stockfish, pgn)
    mine = [turn for turn in turns if turn.white == (white.lower() == PLAYER)]
    bugs = rules.find_bugs(mine)
    good_moves = {turn.ply: find_good_moves(stockfish, turn) for turn in mine if turn.ply in bugs}

    with database.connect() as db:
        save(db, url, turns, bugs, good_moves)
    print(f"{url}: {len(turns)} turns, {len(bugs)} bugs, {time.monotonic() - started:.0f} seconds")
    return True


def take_next_game(db):
    """Claim the newest game that needs checking, so no other checker takes it too."""
    # A game that has been checking for 10 minutes means its checker crashed.
    # After 3 tries we give up on it, so one strange game can't keep us busy forever.
    db.execute(
        """
        UPDATE games SET status = 'failed'
        WHERE status = 'checking' AND checking_since < now() - interval '10 minutes' AND tries >= 3
        """
    )
    return db.execute(
        """
        UPDATE games SET status = 'checking', checking_since = now(), tries = tries + 1
        WHERE url = (
            SELECT url FROM games
            WHERE status = 'waiting'
               OR (status = 'checking' AND checking_since < now() - interval '10 minutes')
            ORDER BY end_time DESC
            LIMIT 1
            FOR UPDATE SKIP LOCKED
        )
        RETURNING url, white, pgn
        """
    ).fetchone()


@dataclass
class Turn:
    """One move, with Stockfish's score before and after it, seen by whoever played it."""

    ply: int
    white: bool
    move: str
    board: chess.Board
    before: chess.engine.Score
    after: chess.engine.Score
    seconds_left: float | None


def go_through(stockfish, pgn):
    """Play the game again and ask Stockfish about the board after every move."""
    game = chess.pgn.read_game(io.StringIO(pgn))
    board = game.board()
    score = stockfish.analyse(board, DEPTH)["score"]

    turns = []
    for node in game.mainline():
        before, player, was = score, board.turn, board.copy(stack=False)
        move = board.san_and_push(node.move)
        score = stockfish.analyse(board, DEPTH)["score"]
        turns.append(
            Turn(
                ply=node.ply(),
                white=player == chess.WHITE,
                move=move,
                board=was,
                before=before.pov(player),
                after=score.pov(player),
                seconds_left=node.clock(),
            )
        )
    return turns


def find_good_moves(stockfish, turn):
    """Return every move that would have been good, best first."""
    options = stockfish.analyse(turn.board, DEPTH, multipv=5)
    best = options[0]["score"].relative
    return [
        option["pv"][0].uci()
        for option in options
        if rules.is_good(option["score"].relative, best)
    ]


def save(db, url, turns, bugs, good_moves):
    """Save everything about one game at once, so it is never half done."""
    for turn in turns:
        after = turn.after if turn.white else -turn.after
        db.execute(
            """
            INSERT INTO moves (game_url, ply, move, score, mate, seconds_left)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT DO NOTHING
            """,
            [url, turn.ply, turn.move, after.score(), after.mate(), turn.seconds_left],
        )
        if turn.ply in bugs:
            db.execute(
                """
                INSERT INTO bugs (game_url, ply, kind, position, good_moves, chance_lost)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT DO NOTHING
                """,
                [
                    url,
                    turn.ply,
                    bugs[turn.ply],
                    turn.board.fen(),
                    good_moves[turn.ply],
                    rules.chance_lost(turn),
                ],
            )
    db.execute("UPDATE games SET status = 'done' WHERE url = %s", [url])


def look_into_next_bug(stockfish):
    """Save what comes after each move in a bug, so the app can say why it was good or bad.

    Return False if every bug already has this.
    """
    with database.connect() as db:
        bug = db.execute(
            """
            SELECT id, position, good_moves, pgn, ply
            FROM bugs JOIN games ON url = game_url
            WHERE NOT EXISTS (SELECT FROM lines WHERE bug_id = id)
            ORDER BY id DESC
            LIMIT 1
            """
        ).fetchone()
    if bug is None:
        return False

    id, position, good_moves, pgn, ply = bug
    _, my_move = moves_around(pgn, ply)
    lines = {move: what_comes_next(stockfish, position, move) for move in [my_move, *good_moves]}
    with database.connect() as db:
        save_lines(db, id, lines)
    print(f"bug {id}: looked into {len(lines)} moves")
    return True


def what_comes_next(stockfish, position, move):
    """Return the next few moves Stockfish expects after this one. None if the game is over."""
    board = chess.Board(position)
    board.push_uci(move)
    if board.is_game_over():
        return []
    return [expected.uci() for expected in stockfish.analyse(board, DEPTH)["pv"][:8]]


def save_lines(db, bug_id, lines):
    for move, next_moves in lines.items():
        db.execute(
            "INSERT INTO lines (bug_id, move, next_moves) VALUES (%s, %s, %s)"
            " ON CONFLICT DO NOTHING",
            [bug_id, move, next_moves],
        )


if __name__ == "__main__":
    main()
