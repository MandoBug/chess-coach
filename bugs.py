"""Pick the next bug to fix, and check my tries."""

import io
from collections import defaultdict

import chess
import chess.pgn

import rules
import why

# Days start at midnight where I live, not in London.
TODAY = "(now() AT TIME ZONE 'America/Los_Angeles')::date"
DAY_TRIED = "(tried_at AT TIME ZONE 'America/Los_Angeles')::date"
DAY_SHOWN = "(shown_at AT TIME ZONE 'America/Los_Angeles')::date"

# My first try at each bug on each day. More tries on the same day don't count.
FIRST_TRIES = f"""
    SELECT DISTINCT ON (bug_id, {DAY_TRIED}) bug_id, {DAY_TRIED}, good FROM solves
    ORDER BY bug_id, {DAY_TRIED}, tried_at, id
"""


def next_bug(db):
    """Return the bug that cost me the most, out of the ones I still have to do today."""
    today = db.execute(f"SELECT {TODAY}").fetchone()[0]
    progress = all_progress(db)
    done_today = f"""
        SELECT bug_id FROM solves WHERE good AND {DAY_TRIED} = {TODAY}
        UNION SELECT bug_id FROM shown WHERE {DAY_SHOWN} = {TODAY}
    """
    for (bug_id,) in db.execute(
        f"SELECT id FROM bugs WHERE id NOT IN ({done_today}) ORDER BY chance_lost DESC, id"
    ):
        if progress[bug_id].is_due(today):
            return one_bug(db, bug_id)
    return None


def fixed_bug(db):
    """Return a fixed bug for my warm-up, the one I haven't seen for the longest time.

    Never one that is due for its check. A wrong try there would open it again,
    and that's not what I need right before a game.
    """
    today = db.execute(f"SELECT {TODAY}").fetchone()[0]
    progress = all_progress(db)
    for (bug_id,) in db.execute("SELECT bug_id FROM solves GROUP BY bug_id ORDER BY max(id)"):
        if not progress[bug_id].is_due(today):
            return one_bug(db, bug_id)
    return None


def one_bug(db, bug_id):
    """Return everything the page needs to show a bug, but never the answer."""
    bug = db.execute(
        f"""
        SELECT kind, position, ply, end_time, pgn, {TODAY}
        FROM bugs JOIN games ON games.url = game_url
        WHERE id = %s
        """,
        [bug_id],
    ).fetchone()
    if bug is None:
        return None
    kind, position, ply, played_on, pgn, today = bug
    their_move, my_move = moves_around(pgn, ply)
    progress = all_progress(db)[bug_id]
    return {
        "id": bug_id,
        "kind": kind,
        "position": position,
        "played_on": played_on,
        "their_move": their_move,
        "my_move": my_move,
        "times_solved": progress.times_solved,
        "times_to_fix": rules.TIMES_TO_FIX,
        "is_check": progress.needs_check(today),
        "can_show_me": can_show_me(db, bug_id),
    }


def moves_around(pgn, ply):
    """Return the move that made this position, and the one I played next in the real game."""
    game = chess.pgn.read_game(io.StringIO(pgn))
    moves = [move.uci() for move in game.mainline_moves()]
    their_move = moves[ply - 2] if ply > 1 else None
    return their_move, moves[ply - 1]


def all_progress(db):
    """Say how far I am with every bug. One I never tried is still at the start."""
    first_tries = defaultdict(list)
    for bug_id, day, good in db.execute(FIRST_TRIES):
        first_tries[bug_id].append((day, good))
    found = {bug_id: rules.follow(days) for bug_id, days in first_tries.items()}
    return defaultdict(rules.Progress, found)


def count_fixed(db):
    """Count the bugs that are fixed. One that failed its check doesn't count anymore."""
    return sum(progress.fixed_on is not None for progress in all_progress(db).values())


def try_move(db, bug_id, move):
    """Save my try and say how good it was. Return None if there is no such bug or move."""
    bug = db.execute("SELECT position, good_moves FROM bugs WHERE id = %s", [bug_id]).fetchone()
    if bug is None or not is_possible(bug[0], move):
        return None

    good_moves = bug[1]
    good = move in good_moves
    db.execute(
        "INSERT INTO solves (bug_id, move, good) VALUES (%s, %s, %s)", [bug_id, move, good]
    )
    return {
        "good": good,
        "best": move == good_moves[0],
        "problem": None if good else what_goes_wrong(bug[0], move),
        # Only shown once I got it right, so a wrong try never gives the answer away.
        "good_moves": good_moves if good else None,
        "why": reasons(db, bug_id) if good else None,
        "times_solved": all_progress(db)[bug_id].times_solved,
        "can_show_me": can_show_me(db, bug_id),
    }


def what_goes_wrong(position, move):
    return why.what_goes_wrong(chess.Board(position), chess.Move.from_uci(move))


def can_show_me(db, bug_id):
    """Three strikes: I can look at the answer after 3 wrong tries today."""
    wrong = db.execute(
        f"""
        SELECT count(*) FROM solves
        WHERE bug_id = %s AND NOT good AND {DAY_TRIED} = {TODAY}
        """,
        [bug_id],
    ).fetchone()[0]
    return wrong >= rules.STRIKES


def show_me(db, bug_id):
    """Give me the answer, and remember that I looked. Return None if it is too early."""
    if not can_show_me(db, bug_id):
        return None
    db.execute("INSERT INTO shown (bug_id) VALUES (%s)", [bug_id])
    good_moves = db.execute("SELECT good_moves FROM bugs WHERE id = %s", [bug_id]).fetchone()[0]
    return {"good_moves": good_moves, "why": reasons(db, bug_id)}


def reasons(db, bug_id):
    """Say why my old move was bad and why each good one is good, with the best reply to each.

    Return None if the checker has not looked into this bug yet.
    """
    rows = db.execute("SELECT move, next_moves FROM lines WHERE bug_id = %s", [bug_id])
    lines = {move: [chess.Move.from_uci(next) for next in line] for move, line in rows}
    if not lines:
        return None

    kind, position, good_moves = db.execute(
        "SELECT kind, position, good_moves FROM bugs WHERE id = %s", [bug_id]
    ).fetchone()
    board = chess.Board(position)
    best = chess.Move.from_uci(good_moves[0])
    missed = why.checkmate_in(board, best, lines[good_moves[0]]) if kind != "worst move" else None
    found = {}
    for move, line in lines.items():
        played = chess.Move.from_uci(move)
        if move in good_moves:
            reason = why.why_good(board, played, line)
            arrows = why.what_to_point_at(board, played)
        else:
            reason = why.why_bad(board, played, line, missed)
            arrows = [] if missed else why.point_at_their_answer(board, played, line)
        found[move] = {"reason": reason, "arrows": arrows}
    return found


def is_possible(position, move):
    try:
        return chess.Move.from_uci(move) in chess.Board(position).legal_moves
    except chess.InvalidMoveError:
        return False
