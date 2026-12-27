"""What counts as a bug, and what counts as fixing it."""

import math

from chess.engine import Mate

# My worst move is a bug if my chance of winning dropped by this much, in percent.
# Any move that loses less than this is good enough to fix one.
BIG_DROP = 10

# A bug is fixed after I get it right on my first try this many times, on different days.
TIMES_TO_FIX = 3

# After this many wrong tries in a day, I can look at the answer.
STRIKES = 3

# Missing a checkmate this many moves away is a bug, even if I was still winning.
QUICK_MATE = Mate(2)


def chance(score):
    """Turn Stockfish's score into a chance of winning. Formula from lichess.org/page/accuracy"""
    hundredths = score.score(mate_score=10000)
    return 100 / (1 + math.exp(-0.00368208 * hundredths))


def chance_lost(turn):
    return chance(turn.before) - chance(turn.after)


def missed_checkmate(turn):
    return turn.before >= QUICK_MATE > turn.after


def find_bugs(turns):
    """Pick the bugs out of my turns in one game. Most games have one or none."""
    bugs = {turn.ply: "missed checkmate" for turn in turns if missed_checkmate(turn)}

    worst = max(turns, key=chance_lost, default=None)
    if worst and chance_lost(worst) >= BIG_DROP:
        bugs.setdefault(worst.ply, "worst move")
    return bugs


def is_good(score, best):
    """If there was a quick checkmate, only a quick checkmate is good enough."""
    if best >= QUICK_MATE:
        return score >= QUICK_MATE
    return chance(best) - chance(score) < BIG_DROP
