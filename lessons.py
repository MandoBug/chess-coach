"""Short lessons: one idea, a few boards that show it, and then puzzles of that kind.

I'm white in most of them, so I only have to think about the idea. In an opening lesson I'm
whoever gets into trouble.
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
    # On some boards I have to play the right move myself, and the next card goes on from there.
    find: str | None = None
    # What to say when I play something else.
    hint: str = ""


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


def after(moves):
    """Play these from the start of a game, like "e4 e5 Nf3", and return the board."""
    board = chess.Board()
    for move in moves.split():
        board.push_san(move)
    return board.fen()


def queen_next_to_king(board):
    king = board.king(board.turn)
    return any(
        board.piece_type_at(square) == chess.QUEEN and chess.square_distance(square, king) == 1
        for square in board.checkers()
    )


def is_a_ladder(board):
    """One piece gives check along the edge, and a rook or queen makes a wall right next to it."""
    king = board.king(board.turn)
    for line_of in (chess.square_rank, chess.square_file):
        edge = line_of(king)
        if edge in (0, 7) and any(line_of(piece) == edge for piece in board.checkers()):
            return any(
                abs(line_of(piece) - edge) == 1 and is_needed(board, piece)
                for kind in (chess.ROOK, chess.QUEEN)
                for piece in board.pieces(kind, not board.turn)
            )
    return False


def is_needed(board, piece):
    """Take this piece off the board. Would the king get away?"""
    without = board.copy()
    without.remove_piece_at(piece)
    return not without.is_checkmate()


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

# Two rooks chase the king to the edge, one row at a time.
WALL = "8/4k3/R7/8/8/8/8/1R4K1 w - - 0 1"
LAST_ROW = "4k3/1R6/R7/8/8/8/8/6K1 w - - 0 1"
TOO_CLOSE = "8/1k6/R7/7R/8/8/8/6K1 w - - 0 1"

# No checkmate yet, but queen to e8 leaves the king one move. Then the board after it.
NOT_YET = "1b4k1/p5p1/8/R7/8/8/4QPPP/6K1 w - - 0 1"
NOW = "1b2Q3/p5pk/8/R7/8/8/5PPP/6K1 w - - 2 2"

# A knight with nobody behind it. Then the same knight with a pawn that protects it.
ALONE = "r4rk1/ppp2ppp/8/3n4/8/2N5/PPP2PPP/R4RK1 w - - 0 1"
PROTECTED = "r4rk1/pp3ppp/2p5/3n4/8/2N5/PPP2PPP/R4RK1 w - - 0 1"
MY_BISHOP_ALONE = "4r1k1/pp3ppp/2p5/8/4B3/8/PPP2PPP/3R2K1 w - - 0 1"

# One piece that can hit two things at once: a knight, a queen and a pawn.
KNIGHT_FORK = "r3k3/pp3ppp/8/3N4/8/8/PP3PPP/6K1 w - - 0 1"
QUEEN_FORK = "r5k1/6pp/8/8/8/8/5PPP/3Q2K1 w - - 0 1"
PAWN_FORK = "r5k1/ppp2ppp/8/2n1r3/8/2P5/PP1P1PPP/R5K1 w - - 0 1"

# A piece that can't move, because something bigger is behind it.
PINNED_KNIGHT = "4k3/pp3ppp/4n3/8/5P2/8/PP4PP/4R1K1 w - - 0 1"
BAD_GUARD = "r3k2r/ppp2ppp/2n5/1B2p3/8/5N2/PPP2PPP/4R1K1 w kq - 0 1"
MY_KNIGHT_PINNED = "rnbqk2r/ppp2ppp/8/8/1b6/2N5/PPP2PPP/R1BQK2R w KQkq - 0 1"

# The Fried Liver, when I'm black. First how I fall for it, then two ways out.
START = "e4 e5 Nf3 Nc6"
TRAP = START + " Bc4 Nf6 Ng5 d5 exd5"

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
    "ladder": Lesson(
        name="The ladder",
        remember="One piece is the wall, the other gives check.",
        theme="mate",
        fits=is_a_ladder,
        cards=[
            Card(
                "One rook makes a wall.",
                "Your rook on a6 covers its whole row, so the king can't cross it.",
                WALL,
                arrows="a6h6",
            ),
            Card(
                "The other one gives check.",
                "Rook to b7. He can't go down because of the wall, so he has to step back.",
                WALL,
                move="b1b7",
                arrows="a6h6 b7h7",
            ),
            Card(
                "Now they swap jobs.",
                "The rook on b7 is the wall now. Rook to a8 is checkmate, because he has no rows left.",
                LAST_ROW,
                move="a6a8",
                arrows="b7h7 a8h8",
            ),
            Card(
                "If he gets close, move far away.",
                "He was about to take your rook. Slide it along the same row, and the wall still stands.",
                TOO_CLOSE,
                move="a6g6",
                arrows="g6a6",
            ),
        ],
    ),
    "checkmate-in-2": Lesson(
        name="Checkmate in 2",
        remember="Find a check that leaves him one move, then look again.",
        theme="mateIn2",
        cards=[
            Card(
                "No checkmate yet?",
                "Then look for a check that leaves him only one move. Then you know what he plays.",
                NOT_YET,
                arrows="e2e8",
            ),
            Card(
                "Queen to e8.",
                "He can only go to h7. So look at that board in your head, before you move your queen.",
                NOT_YET,
                move="e2e8",
                arrows="g8h7",
            ),
            Card(
                "Now look at every check again.",
                "Rook to h5 is checkmate. Your queen covers his way back, and your rook covers h6.",
                NOW,
                move="a5h5",
                arrows="e8g8 e8g6 h5h6",
            ),
        ],
    ),
    "free-pieces": Lesson(
        name="Free pieces",
        remember="Is one of their pieces left alone?",
        theme="hangingPiece",
        cards=[
            Card(
                "Who is behind that piece?",
                "Your knight can take theirs on d5. Before you do, look for anything that protects it.",
                ALONE,
                arrows="c3d5",
            ),
            Card(
                "Nobody, so it's free.",
                "Knight takes d5, and nothing can take you back. You just won a whole knight.",
                ALONE,
                move="c3d5",
            ),
            Card(
                "Now a pawn is behind it.",
                "Same move, but the pawn takes you back. That's a trade, not a free piece.",
                PROTECTED,
                move="c3d5",
                arrows="c6d5",
            ),
            Card(
                "Yours can be alone too.",
                "Their rook looks at your bishop, and nobody is behind it. Check this before you move.",
                MY_BISHOP_ALONE,
                arrows="e8e4",
            ),
            Card(
                "One small move can fix it.",
                "Pawn to f3 protects the bishop. Moving the bishop away works too.",
                MY_BISHOP_ALONE,
                move="f2f3",
                arrows="f3e4",
            ),
        ],
    ),
    "forks": Lesson(
        name="Forks",
        remember="Can one move hit two things at once?",
        theme="fork",
        cards=[
            Card(
                "One piece, two targets.",
                "They can only move one thing at a time. So hit two at once. Look at c7 here.",
                KNIGHT_FORK,
                arrows="d5c7",
            ),
            Card(
                "Knight to c7, check.",
                "It hits the king and the rook. He has to move his king, and then you take the rook.",
                KNIGHT_FORK,
                move="d5c7",
                arrows="c7e8 c7a8",
            ),
            Card(
                "Queens do it from far away.",
                "Queen to d5 is check, and she also looks at the rook in the corner.",
                QUEEN_FORK,
                move="d1d5",
                arrows="d5g8 d5a8",
            ),
            Card(
                "Even a small pawn can do it.",
                "Pawn to d4 hits the knight and the rook. They save the rook, and you take the knight.",
                PAWN_FORK,
                move="d2d4",
                arrows="d4c5 d4e5",
            ),
        ],
    ),
    "pins": Lesson(
        name="Pins",
        remember="Which of their pieces can't move?",
        theme="pin",
        cards=[
            Card(
                "This knight is stuck.",
                "Their king is right behind it. If it moves, your rook hits the king, so it can't.",
                PINNED_KNIGHT,
                arrows="e1e6",
            ),
            Card(
                "So attack it again.",
                "Pawn to f5. The knight can't run away, so you take it next.",
                PINNED_KNIGHT,
                move="f4f5",
                arrows="f5e6 e1e6",
            ),
            Card(
                "A stuck piece is a bad guard.",
                "Their knight looks like it protects e5. But your bishop pins it, so the pawn was free.",
                BAD_GUARD,
                move="f3e5",
                arrows="b5c6",
            ),
            Card(
                "They can pin you too.",
                "Their bishop pins your knight to your king. Until you fix it, that knight can't move.",
                MY_KNIGHT_PINNED,
                arrows="b4c3",
            ),
            Card(
                "Castle, and the pin is gone.",
                "Your king isn't behind the knight anymore, so it can move again.",
                MY_KNIGHT_PINNED,
                move="e1g1",
            ),
        ],
    ),
    "fried-liver": Lesson(
        name="The Fried Liver",
        remember="Who attacks f7 or f2, and who protects it?",
        theme="attackingF2F7",
        cards=[
            Card(
                "They want your f7 pawn.",
                "Only your king protects it, and their bishop already looks at it.",
                after(START),
                move="f1c4",
                arrows="c4f7",
            ),
            Card(
                "Knight to f6 lets them in.",
                "Their knight jumps to g5, and now two pieces look at f7.",
                after(START + " Bc4 Nf6"),
                move="f3g5",
                arrows="c4f7 g5f7",
            ),
            Card(
                "This is the Fried Liver.",
                "You pushed d5, they took, and you took back. Now their knight hits your queen and rook.",
                after(TRAP + " Nxd5"),
                move="g5f7",
                arrows="f7d8 f7h8",
            ),
            Card(
                "Your king gets dragged out.",
                "He can take the knight, but the queen gives check. To save your knight he walks to e6.",
                after(TRAP + " Nxd5 Nxf7 Kxf7"),
                move="d1f3",
                arrows="f3f7 c4d5",
            ),
            Card(
                "Go back. What do you play?",
                "Get a piece out, but keep the way from your queen to g5 open.",
                after(START),
                move="f1c4",
                find="f8c5",
                hint="Use your bishop, and not to e7. It would stand in front of your queen there.",
            ),
            Card(
                "Bishop to c5.",
                "Your queen looks at g5 now, so their knight can't jump there for free.",
                after(START + " Bc4"),
                move="f8c5",
                arrows="d8g5",
            ),
            Card(
                "They try it anyway.",
                "Make them pay for it.",
                after(START + " Bc4 Bc5"),
                move="f3g5",
                find="d8g5",
                hint="Nobody protects that knight. Who can take it?",
            ),
            Card(
                "A free knight.",
                "Nothing can take your queen back. In your next moves, castle, so your rook helps f7 too.",
                after(START + " Bc4 Bc5 Ng5"),
                move="d8g5",
            ),
            Card(
                "What if your knight is already on f6?",
                "They jumped to g5, so f7 is in danger. Put a pawn in front of their bishop.",
                after(START + " Bc4 Nf6"),
                move="f3g5",
                find="d7d5",
                hint="The bishop looks from c4 to f7. Which pawn can stand in between with two steps?",
            ),
            Card(
                "They take your pawn.",
                "Don't take back, that's the trap. Hit their bishop with your other knight.",
                after(START + " Bc4 Nf6 Ng5 d5"),
                move="e4d5",
                find="c6a5",
                hint="Use the knight on c6. From the edge of the board it looks at their bishop.",
            ),
            Card(
                "Knight to a5.",
                "Their bishop has to move, and f7 is safe. You're a pawn down, but it's about even.",
                after(TRAP),
                move="c6a5",
                arrows="a5c4",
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
        "find": card.find,
        "hint": card.hint,
    }
