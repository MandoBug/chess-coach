"""What counts as a bug, and what counts as fixing it."""

import math
from dataclasses import dataclass
from datetime import date, timedelta

from chess.engine import Mate

# A move is a mistake if my chance of winning dropped by this much, in percent.
# Any move that loses less than this is good enough to fix a bug.
BIG_DROP = 10

# Only my worst mistakes in a game become bugs. Each one takes 3 days to fix,
# so a really bad game would keep me busy for weeks.
MOST_BUGS = 2

# A bug is fixed after I get it right on my first try this many times, on different days.
TIMES_TO_FIX = 3

# This long after I fix a bug, it comes back once to see if it stuck. Being late is fine.
CHECK_AFTER = timedelta(days=7)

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


def is_mistake(turn):
    return chance_lost(turn) >= BIG_DROP


def find_bugs(turns):
    """Pick the bugs out of my turns in one game: missed checkmates, and my worst moves."""
    bugs = {turn.ply: "missed checkmate" for turn in turns if missed_checkmate(turn)}

    mistakes = sorted(filter(is_mistake, turns), key=chance_lost, reverse=True)
    for turn in mistakes[:MOST_BUGS]:
        bugs.setdefault(turn.ply, "worst move")
    return bugs


def is_good(score, best):
    """If there was a quick checkmate, only a quick checkmate is good enough."""
    if best >= QUICK_MATE:
        return score >= QUICK_MATE
    return chance(best) - chance(score) < BIG_DROP


@dataclass
class Progress:
    """How far I am with one bug."""

    times_solved: int = 0
    fixed_on: date | None = None
    passed_check: bool = False

    def is_due(self, today):
        """Do I still have to work on this one?"""
        return self.fixed_on is None or self.needs_check(today)

    def needs_check(self, today):
        if self.fixed_on is None or self.passed_check:
            return False
        return today >= self.fixed_on + CHECK_AFTER


def follow(first_tries):
    """Go through my first try of each day, oldest first, and see how far I got."""
    progress = Progress()
    for day, good in first_tries:
        if progress.needs_check(day):
            if good:
                progress.passed_check = True
            else:
                progress = Progress()  # It didn't stick, so the bug opens again.
        elif good and progress.fixed_on is None:
            progress.times_solved += 1
            if progress.times_solved == TIMES_TO_FIX:
                progress.fixed_on = day
    return progress
