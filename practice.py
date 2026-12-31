"""Pick the next puzzle, check my moves, and keep track of my level and my lessons."""

import chess

import lessons
import why
from bugs import DAY_TRIED, TODAY, is_possible

# Where I start. It's easy on purpose, and after that every puzzle moves me up or down.
START_LEVEL = 600

# The most that one puzzle can move my level.
BIGGEST_STEP = 40

# Short ones only, while I'm learning. This many moves of mine at most.
LONGEST = 4

# A lesson gives me puzzles this much easier, so I can think about the new idea.
EASIER = 100

# The warm-up before a game is even easier. Missing a hard one right before I play is no fun.
WARM_UP = "warm-up"
WARM_UP_EASIER = 200

# How many puzzles to look at when a lesson needs a certain kind of last board.
LOOK_THROUGH = 5000

# A puzzle I missed comes back after this many days, until I get it on my first try.
COMES_BACK_AFTER = 3

# My first try at each puzzle on each day, just like with bugs.
FIRST_TRIES = f"""
    SELECT DISTINCT ON (puzzle_id, {DAY_TRIED}) puzzle_id, {DAY_TRIED} AS day, good, lesson
    FROM puzzle_tries
    ORDER BY puzzle_id, {DAY_TRIED}, tried_at, id
"""


def next_puzzle(db, lesson=None):
    """Return one I missed a few days ago, or else a new one near my level.

    In a lesson it's always a new one that fits the lesson, and in the warm-up a new easy one.
    """
    level = my_level(db)
    missed = None
    if lesson == WARM_UP:
        puzzle = find_new(db, level - WARM_UP_EASIER)
    elif lesson:
        kind = lessons.LESSONS[lesson]
        puzzle = find_new(db, level - EASIER, kind.theme, kind.fits)
    else:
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


def find_new(db, level, theme=None, fits=None):
    """Pick any puzzle close to this level that I never tried.

    The board always promotes to a queen, so skip the ones that need another piece.
    """
    rows = db.execute(
        """
        SELECT id, position, moves FROM puzzles
        WHERE id NOT IN (SELECT puzzle_id FROM puzzle_tries)
          AND cardinality(moves) <= 2 * %s
          AND NOT 'underPromotion' = ANY(themes)
          AND (%s::text IS NULL OR %s = ANY(themes))
        ORDER BY abs(rating - %s) / 50, random()
        LIMIT %s
        """,
        [LONGEST, theme, theme, level, LOOK_THROUGH if fits else 1],
    )
    for id, position, moves in rows:
        if fits is None or fits(board_after(position, moves)):
            return id, position, moves
    return None


def my_level(db):
    """Go through the first time I saw each puzzle, and move my level up or down each time.

    A hard puzzle moves me up more when I get it, and an easy one moves me down more when I miss.
    Lessons don't count, because they tell me what to look for. The warm-up doesn't either,
    so there is nothing to lose right before a game.
    """
    level = START_LEVEL
    for good, rating in db.execute(
        """
        SELECT good, rating FROM (
            SELECT DISTINCT ON (puzzle_id) * FROM puzzle_tries ORDER BY puzzle_id, tried_at, id
        ) AS first_times
        WHERE lesson IS NULL
        ORDER BY tried_at, id
        """
    ):
        expected = 1 / (1 + 10 ** ((rating - level) / 400))
        level += BIGGEST_STEP * (good - expected)
    return round(level)


def try_moves(db, puzzle_id, my_moves, lesson=None):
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
            "INSERT INTO puzzle_tries (puzzle_id, rating, good, lesson) VALUES (%s, %s, %s, %s)",
            [puzzle_id, rating, good, lesson],
        )
    played = [*moves[: 1 + 2 * turn], newest]
    return {
        "good": good,
        "done": done,
        "reply": replies[turn] if good and not done else None,
        "problem": None if good else what_goes_wrong(position, played),
        # These only once I'm done, so they never give anything away.
        "why": reasons(position, played) if done else None,
        "themes": themes if done else None,
        "first_try": got_it_first_try(db, puzzle_id) if done else None,
        "level": my_level(db),
        "found": count_found(db).get(lesson, 0) if lesson else None,
    }


def my_lessons(db):
    """List every lesson, and how many of its puzzles I got right on the first try."""
    found = count_found(db)
    return [
        {"id": id, "name": lesson.name, "found": found.get(id, 0), "to_find": lessons.TO_FIND}
        for id, lesson in lessons.LESSONS.items()
    ]


def one_lesson(db, id):
    """Return a lesson with its boards, or None if there is no such lesson."""
    if id not in lessons.LESSONS:
        return None
    return {**lessons.show(id), "found": count_found(db).get(id, 0)}


def count_found(db):
    """Count the puzzles I got right on the first try in each lesson, like {"every-check": 3}."""
    return dict(
        db.execute(
            f"""
            SELECT lesson, count(DISTINCT puzzle_id) FROM ({FIRST_TRIES}) AS first_tries
            WHERE good AND lesson IS NOT NULL
            GROUP BY lesson
            """
        ).fetchall()
    )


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
    position, moves, _, themes = get_puzzle(db, puzzle_id)
    return {"moves": moves, "themes": themes, "why": reasons(position, moves)}


def reasons(position, moves):
    """Say why each of my moves works, and at the end what I won with all of them.

    The arrows are for the board, so I can see what the words mean.
    """
    board = chess.Board(position)
    line = [chess.Move.from_uci(move) for move in moves]
    won = why.what_i_won(board.copy(), line) if len(line) > 2 else None

    found = []
    for number, move in enumerate(line):
        if number % 2 == 1:
            reason = why.why_good(board, move, line[number + 1 :])
            found.append({"reason": reason, "arrows": why.what_to_point_at(board, move)})
        board.push(move)
    if won:
        found[-1]["reason"] += f" In the end you win {won}."
    return found


def what_goes_wrong(position, moves):
    """Say what my last move does to me, if it was a wrong one."""
    *earlier, wrong = moves
    return why.what_goes_wrong(board_after(position, earlier), chess.Move.from_uci(wrong))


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
