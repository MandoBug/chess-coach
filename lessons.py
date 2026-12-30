"""Short lessons: one idea, a few boards that show it, and then puzzles of that kind.

I'm always white here, so I only have to think about the idea.
"""

from dataclasses import dataclass

import chess

# A lesson is done after I get this many of its puzzles right on the first try.
TO_FIND = 5


@dataclass(frozen=True)
class Card:
    """One board with a few words about it."""

    title: str
    words: str
    position: str
    # What I play first, like "d7e8". Then the card shows the board after it.
    move: str | None = None
    arrows: str = ""


@dataclass(frozen=True)
class Lesson:
    name: str
    # One short line to think about during its puzzles.
    remember: str
    # What Lichess calls this kind of puzzle.
    theme: str
    cards: list[Card]


# My queen has four checks here, and only one of them is checkmate.
FOUR_CHECKS = "6k1/3Q1ppp/8/b3N3/8/8/5PPP/6K1 w - - 0 1"

LESSONS = {
    "every-check": Lesson(
        name="Look at every check",
        remember="Look at every check you have.",
        theme="mateIn1",
        cards=[
            Card(
                "A checkmate is always a check.",
                "So before you move, find every check you have. Here your queen has 4.",
                FOUR_CHECKS,
                arrows="d7c8 d7d8 d7e8 d7f7",
            ),
            Card(
                "Can they block it?",
                "Queen to c8. Their bishop can step in between, so it's not checkmate.",
                FOUR_CHECKS,
                move="d7c8",
                arrows="a5d8",
            ),
            Card(
                "Can they take it?",
                "Queen to d8. Their bishop just takes her.",
                FOUR_CHECKS,
                move="d7d8",
                arrows="a5d8",
            ),
            Card(
                "Can the king run?",
                "Queen takes f7. He steps into the corner.",
                FOUR_CHECKS,
                move="d7f7",
                arrows="g8h8",
            ),
            Card(
                "No block, no take, no run.",
                "Queen to e8 is checkmate. She covers f8 and h8, and his own pawns block the rest.",
                FOUR_CHECKS,
                move="d7e8",
                arrows="e8f8 e8h8",
            ),
        ],
    ),
}


def show(id):
    """Return one lesson the way the page needs it."""
    lesson = LESSONS[id]
    return {
        "id": id,
        "name": lesson.name,
        "remember": lesson.remember,
        "to_find": TO_FIND,
        "cards": [show_card(card) for card in lesson.cards],
    }


def show_card(card):
    board = chess.Board(card.position)
    if card.move:
        board.push_uci(card.move)
    return {
        "title": card.title,
        "words": card.words,
        "position": board.fen(),
        "last_move": card.move,
        "arrows": card.arrows.split(),
    }
