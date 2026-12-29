"""Pick the next puzzle, check my moves, and keep track of my level."""

import chess

from bugs import DAY_TRIED, TODAY, is_possible

# Where I start. It's easy on purpose, and after that every puzzle moves me up or down.
START_LEVEL = 600

# The most that one puzzle can move my level.
BIGGEST_STEP = 40

# Short ones only, while I'm learning. This many moves of mine at most.
LONGEST = 4

# A puzzle I missed comes back after this many days, until I get it on my first try.
COMES_BACK_AFTER = 3

# My first try at each puzzle on each day, just like with bugs.
FIRST_TRIES = f"""
    SELECT DISTINCT ON (puzzle_id, {DAY_TRIED}) puzzle_id, {DAY_TRIED} AS day, good
    FROM puzzle_tries
    ORDER BY puzzle_id, {DAY_TRIED}, tried_at, id
"""


def next_puzzle(db):
    """Return one I missed a few days ago, or else a new one near my level."""
    level = my_level(db)
    missed = find_missed(db)
    puzzle = missed or find_new(db, level)
    if puzzle is None:
        return None
    id, position, moves = puzzle
    return {
        "id": id,
        # Right before their move, so the page can play it and I see what they did.
        "position": position,
        "their_move": moves[0],
        "moves_to_find": len(moves) // 2,
        "seen_before": missed is not None,
        "level": level,
    }


def find_missed(db):
    return db.execute(
        f"""
        SELECT id, position, moves
        FROM (
            SELECT DISTINCT ON (puzzle_id) puzzle_id, day, good
            FROM ({FIRST_TRIES}) AS first_tries
            ORDER BY puzzle_id, day DESC
        ) AS last_time
        JOIN puzzles ON puzzles.id = puzzle_id
        WHERE NOT good AND day <= {TODAY} - %s
        ORDER BY day, id
        LIMIT 1
        """,
        [COMES_BACK_AFTER],
    ).fetchone()


def find_new(db, level):
    """Pick any puzzle close to my level that I never tried.

    The board always promotes to a queen, so skip the ones that need another piece.
    """
    return db.execute(
        """
        SELECT id, position, moves FROM puzzles
        WHERE id NOT IN (SELECT puzzle_id FROM puzzle_tries)
          AND cardinality(moves) <= 2 * %s
          AND NOT 'underPromotion' = ANY(themes)
        ORDER BY abs(rating - %s) / 50, random()
        LIMIT 1
        """,
        [LONGEST, level],
    ).fetchone()


def my_level(db):
    """Go through the first time I saw each puzzle, and move my level up or down each time.

    A hard puzzle moves me up more when I get it, and an easy one moves me down more when I miss.
    """
    level = START_LEVEL
    for good, rating in db.execute(
        """
        SELECT good, rating FROM (
            SELECT DISTINCT ON (puzzle_id) * FROM puzzle_tries ORDER BY puzzle_id, tried_at, id
        ) AS first_times
        ORDER BY tried_at, id
        """
    ):
        expected = 1 / (1 + 10 ** ((rating - level) / 400))
        level += BIGGEST_STEP * (good - expected)
    return round(level)


def try_moves(db, puzzle_id, my_moves):
    """Check my newest move. Return None if there is no such puzzle or move.

    The page sends all my moves so far, so the server has nothing to remember in between.
    """
    puzzle = get_puzzle(db, puzzle_id)
    if puzzle is None:
        return None
    position, moves, rating, themes = puzzle
    answers, replies = moves[1::2], moves[2::2]

    *earlier, newest = my_moves
    turn = len(earlier)
    if turn >= len(answers) or earlier != answers[:turn]:
        return None
    board = board_after(position, moves[: 1 + 2 * turn])
    if not is_possible(board.fen(), newest):
        return None

    board.push_uci(newest)
    checkmate = board.is_checkmate()  # Any checkmate is good enough, even a different one.
    good = checkmate or newest == answers[turn]
    done = checkmate or (good and turn == len(answers) - 1)
    if done or not good:
        db.execute(
            "INSERT INTO puzzle_tries (puzzle_id, rating, good) VALUES (%s, %s, %s)",
            [puzzle_id, rating, good],
        )
    return {
        "good": good,
        "done": done,
        "reply": replies[turn] if good and not done else None,
        # These two only once I'm done, so they never give anything away.
        "themes": themes if done else None,
        "first_try": got_it_first_try(db, puzzle_id) if done else None,
        "level": my_level(db),
    }


def show_me(db, puzzle_id):
    """Give me all the moves. Return None if I didn't try yet today."""
    missed_today = db.execute(
        f"""
        SELECT 1 FROM puzzle_tries
        WHERE puzzle_id = %s AND NOT good AND {DAY_TRIED} = {TODAY}
        """,
        [puzzle_id],
    ).fetchone()
    if not missed_today:
        return None
    _, moves, _, themes = get_puzzle(db, puzzle_id)
    return {"moves": moves, "themes": themes}


def got_it_first_try(db, puzzle_id):
    return db.execute(
        f"SELECT good FROM ({FIRST_TRIES}) AS first_tries WHERE puzzle_id = %s AND day = {TODAY}",
        [puzzle_id],
    ).fetchone()[0]


def get_puzzle(db, puzzle_id):
    return db.execute(
        "SELECT position, moves, rating, themes FROM puzzles WHERE id = %s", [puzzle_id]
    ).fetchone()


def board_after(position, moves):
    board = chess.Board(position)
    for move in moves:
        board.push_uci(move)
    return board
