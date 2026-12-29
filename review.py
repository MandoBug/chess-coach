"""Look back at my games: how my chances changed, what I got wrong and what I did well."""

import io
from collections import defaultdict
from dataclasses import dataclass

import chess
import chess.pgn
from chess.engine import Cp, Mate, MateGiven, Score

import rules
import why
from player import PLAYER
from stats import how_it_ended

# They made a mistake, and I lost less than this right after. So I made them pay for it.
SMALL_DROP = 5


@dataclass
class Turn:
    """One move by either side. The scores are how good it is for me, before and after it."""

    ply: int
    mine: bool
    move: str
    before: Score
    after: Score
    expected: list[str] | None  # What Stockfish thinks comes next.


def my_games(db):
    """List my games, newest first, with how many mistakes I made in each one."""
    turns = all_turns(db)
    games = db.execute("SELECT url, white, end_time, status, raw FROM games ORDER BY end_time DESC")
    return [
        {
            "id": url.split("/")[-1],
            "played_on": played_on,
            "status": status if status != "done" or has_lines(turns[url]) else "checking",
            "mistakes": len(find_mistakes(turns[url])),
            **how_it_ended(raw, white),
        }
        for url, white, played_on, status, raw in games
    ]


def review(db, game_id):
    """Go through one game. Return None if there is no such game, or it is not checked yet."""
    game = db.execute(
        """
        SELECT url, white, end_time, pgn, raw FROM games
        WHERE status = 'done' AND split_part(url, '/', -1) = %s
        """,
        [game_id],
    ).fetchone()
    if game is None:
        return None
    url, white, played_on, pgn, raw = game
    turns = all_turns(db, url)[url]
    if not has_lines(turns):
        return None

    mine = [turn for turn in turns if turn.mine]
    return {
        "id": game_id,
        "played_on": played_on,
        **how_it_ended(raw, white),
        # My chance of winning after every move, in percent. The first one is the empty start.
        "chances": [50, *(round(rules.chance(turn.after)) for turn in turns)],
        "my_moves": len(mine),
        "mistakes": len(find_mistakes(turns)),
        "moments": find_moments(turns, chess.pgn.read_game(io.StringIO(pgn)), find_bugs(db, url)),
    }


def all_turns(db, only_url=None):
    """Load every move of every checked game, or only of one."""
    rows = db.execute(
        """
        SELECT url, white, ply, move, score, mate, next_moves
        FROM moves JOIN games ON url = game_url
        WHERE status = 'done' AND url = coalesce(%s, url)
        ORDER BY url, ply
        """,
        [only_url],
    )
    turns = defaultdict(list)
    for url, white, ply, move, score, mate, expected in rows:
        i_am_white = white.lower() == PLAYER
        white_moved = ply % 2 == 1
        before = turns[url][-1].after if turns[url] else Cp(0)
        after = for_white(score, mate, white_moved)
        turns[url].append(
            Turn(
                ply=ply,
                mine=white_moved == i_am_white,
                move=move,
                before=before,
                after=after if i_am_white else -after,
                expected=expected,
            )
        )
    return turns


def for_white(score, mate, white_moved):
    """Turn a saved score back into one of Stockfish's. "Checkmate in 0" is for who just moved."""
    if mate is None:
        return Cp(score)
    if mate == 0:
        return MateGiven if white_moved else -MateGiven
    return Mate(mate)


def has_lines(turns):
    """Games from before December 29 have to go through Stockfish once more for these."""
    return all(turn.expected is not None for turn in turns)


def find_mistakes(turns):
    return [turn for turn in turns if turn.mine and rules.is_mistake(turn)]


def find_bugs(db, url):
    """For each bug in this game: its number, and if I know the answer already."""
    rows = db.execute(
        """
        SELECT ply, id,
               EXISTS (SELECT FROM solves WHERE bug_id = bugs.id AND good)
               OR EXISTS (SELECT FROM shown WHERE bug_id = bugs.id)
        FROM bugs WHERE game_url = %s
        """,
        [url],
    )
    return {ply: {"id": id, "solved": solved} for ply, id, solved in rows}


def find_moments(turns, game, bugs):
    """Play the game again, and stop at every move worth looking at."""
    board = game.board()
    moments = []
    for before, turn in zip([None, *turns], turns, strict=False):
        move = board.parse_san(turn.move)
        kind = kind_of_moment(before, turn)
        why_it_matters = kind and explain(board, move, kind, before, turn, bugs.get(turn.ply))
        if why_it_matters:
            moments.append(
                {
                    "kind": kind,
                    "ply": turn.ply,
                    "position": board.fen(),
                    "their_move": board.peek().uci() if board.move_stack else None,
                    "move": move.uci(),
                    **why_it_matters,
                }
            )
        board.push(move)
    return moments


def kind_of_moment(before, turn):
    """Name what happened on my move, or return None if it was nothing special."""
    if not turn.mine or before is None:
        return None
    # Their score went down, so mine went up.
    they_slipped = -rules.chance_lost(before) >= rules.BIG_DROP
    if rules.missed_checkmate(turn):
        return "missed checkmate"
    if rules.is_mistake(turn):
        return "missed chance" if they_slipped else "mistake"
    if they_slipped and rules.chance_lost(turn) < SMALL_DROP:
        return "caught"
    return None


def explain(board, move, kind, before, turn, bug):
    """Say why my move was good or bad, and what was better. None if there is nothing to say."""
    next_moves = [chess.Move.from_uci(next) for next in turn.expected]
    if kind == "caught":
        reason = why.why_good(board, move, next_moves)
        if reason.startswith(why.QUIET):
            return None
        arrows = why.what_to_point_at(board, move)
        return {"reason": reason, "arrows": arrows, "better": None, "bug": None}

    # The first move of a game can't be bad enough to end up here, so there is always a "before".
    best, *rest = [chess.Move.from_uci(next) for next in before.expected]
    missed = why.checkmate_in(board, best, rest) if kind == "missed checkmate" else None
    better = {
        "move": best.uci(),
        "reason": why.why_good(board, best, rest),
        "arrows": why.what_to_point_at(board, best),
    }
    # An open bug keeps its answer to itself, so I can still find it on my own.
    is_open_bug = bug is not None and not bug["solved"]
    return {
        "reason": why.why_bad(board, move, next_moves, missed),
        "arrows": [] if missed else why.point_at_their_answer(board, move, next_moves),
        "better": None if is_open_bug else better,
        "bug": bug,
    }
