"""Short lessons: one idea, a few boards that show it, and then puzzles of that kind.

I'm always white here, so I only have to think about the idea.
"""

from collections.abc import Callable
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
    # For a kind that Lichess has no name for: is this last board one of them?
    fits: Callable[[chess.Board], bool] | None = None


def queen_next_to_king(board):
    king = board.king(board.turn)
    return any(
        board.piece_type_at(square) == chess.QUEEN and chess.square_distance(square, king) == 1
        for square in board.checkers()
    )


# My queen has four checks here, and only one of them is checkmate.
FOUR_CHECKS = "6k1/3Q1ppp/8/b3N3/8/8/5PPP/6K1 w - - 0 1"

# My queen and my bishop both look at h7. Then the same board without the bishop.
WITH_BISHOP = "5rk1/5pp1/8/7Q/8/3B4/5PPP/6K1 w - - 0 1"
NO_BISHOP = "5rk1/5pp1/8/7Q/8/8/5PPP/6K1 w - - 0 1"
WITH_PAWN = "5rk1/5p1p/5PpQ/8/8/8/5PPP/6K1 w - - 0 1"

# The king sits behind his own pawns. Then the same, but a rook guards the row.
OPEN_ROW = "6k1/5ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1"
GUARDED_ROW = "r5k1/5ppp/8/8/8/8/3R1PPP/3R2K1 w - - 0 1"
AFTER_THE_TRADE = "3r2k1/5ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1"
MY_OWN_ROW = "3r2k1/5ppp/8/8/8/8/5PPP/6K1 w - - 0 1"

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
    "queen-and-helper": Lesson(
        name="The queen and a helper",
        remember="Can your queen stand next to the king?",
        theme="mateIn1",
        fits=queen_next_to_king,
        cards=[
            Card(
                "Your queen can stand right next to the king.",
                "But only with a helper. Here your queen and your bishop both look at h7.",
                WITH_BISHOP,
                arrows="h5h7 d3h7",
            ),
            Card(
                "Queen to h7, checkmate.",
                "He can't take her, because your bishop protects her. She covers the corner, and "
                "his own pieces block the rest.",
                WITH_BISHOP,
                move="h5h7",
                arrows="d3h7 h7h8",
            ),
            Card(
                "Without a helper, he takes her.",
                "Same move, but no bishop. So first ask who protects your queen.",
                NO_BISHOP,
                move="h5h7",
                arrows="g8h7",
            ),
            Card(
                "Any piece can help, even a pawn.",
                "Your pawn on f6 protects g7. Queen to g7 is checkmate.",
                WITH_PAWN,
                move="h6g7",
                arrows="f6g7",
            ),
        ],
    ),
    "back-row": Lesson(
        name="The back row",
        remember="Is their king stuck behind his own pawns?",
        theme="backRankMate",
        cards=[
            Card(
                "His own pawns can trap him.",
                "He can't step forward here. A check on his last row leaves him nowhere to go.",
                OPEN_ROW,
                arrows="d1d8",
            ),
            Card(
                "Rook to d8, checkmate.",
                "Your rook covers the whole row, and his own pawns block the rest.",
                OPEN_ROW,
                move="d1d8",
                arrows="d8f8 d8h8",
            ),
            Card(
                "What if a rook guards the row?",
                "Then bring two attackers. The first one gets traded, and the second one finishes.",
                GUARDED_ROW,
                arrows="a8d8 d2d8",
            ),
            Card(
                "Two attackers beat one guard.",
                "After the trade, nobody guards the row anymore. Rook takes d8 is checkmate.",
                AFTER_THE_TRADE,
                move="d1d8",
                arrows="d8f8 d8h8",
            ),
            Card(
                "This can happen to you too.",
                "Their rook wants to get to d1. Move one pawn, like h3, and your king has a way out.",
                MY_OWN_ROW,
                move="h2h3",
                arrows="d8d1 g1h2",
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
