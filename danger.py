"""Spot the danger: which pieces on this board could be taken for free?

A piece is in danger when something attacks it and nothing protects it.
Pawns and kings don't count here, on either side.
"""

import io
import random

import chess
import chess.pgn

from player import PLAYER
from words import arrow, join, piece_name, which_piece

# More than this on one board is a mess, not practice.
MOST_IN_DANGER = 4

# How many games or puzzles to go through before giving up on them.
LOOK_AT = 20


def next_board(db):
    """Find a board I haven't seen here, from my own games first and then from the puzzles."""
    seen = {position for (position,) in db.execute("SELECT DISTINCT position FROM danger_taps")}
    for board, me in [*boards_from_my_games(db), *boards_from_puzzles(db)]:
        if board.fen() not in seen and is_good_practice(board):
            return {
                "position": board.fen(),
                "last_move": board.peek().uci(),
                "me": chess.COLOR_NAMES[me],
                "to_find": len(find_loose_pieces(board)),
            }
    return None


def boards_from_my_games(db):
    """Every board from a few random games of mine, mixed up."""
    boards = []
    for pgn, white in db.execute(
        "SELECT pgn, white FROM games WHERE status = 'done' ORDER BY random() LIMIT %s", [LOOK_AT]
    ):
        game = chess.pgn.read_game(io.StringIO(pgn))
        me = white.lower() == PLAYER
        board = game.board()
        for move in game.mainline_moves():
            board.push(move)
            boards.append((board.copy(stack=1), me))
    random.shuffle(boards)
    return boards


def boards_from_puzzles(db):
    """A few random puzzles, right after their first move."""
    for position, their_move in db.execute(
        "SELECT position, moves[1] FROM puzzles ORDER BY random() LIMIT %s", [LOOK_AT]
    ):
        board = chess.Board(position)
        board.push_uci(their_move)
        yield board, board.turn


def is_good_practice(board):
    """Something is in danger, and no pinned piece makes the answer confusing."""
    if not 1 <= len(find_loose_pieces(board)) <= MOST_IN_DANGER:
        return False
    return all(
        square in board.pin(board.color_at(other), other)
        for square in find_pieces(board)
        for other in attackers(board, square) | protectors(board, square)
    )


def find_loose_pieces(board):
    """Return every square with a piece that is attacked and not protected."""
    return [
        square
        for square in find_pieces(board)
        if attackers(board, square) and not protectors(board, square)
    ]


def find_pieces(board):
    """Return every square with a knight, bishop, rook or queen, from both sides."""
    return [
        square
        for square in chess.SquareSet(board.occupied)
        if board.piece_type_at(square) not in (chess.PAWN, chess.KING)
    ]


def attackers(board, square):
    return board.attackers(not board.color_at(square), square)


def protectors(board, square):
    return board.attackers(board.color_at(square), square)


def tap(db, position, square, me):
    """Check one piece I tapped, and say why it is in danger or not. Return None if it's empty."""
    board = chess.Board(position)
    at = chess.parse_square(square)
    kind = board.piece_type_at(at)
    if kind is None:
        return None
    if kind in (chess.PAWN, chess.KING):
        return {"counts": False, "good": False, "reason": None, "arrows": []}

    good = at in find_loose_pieces(board)
    db.execute(
        "INSERT INTO danger_taps (position, square, good) VALUES (%s, %s, %s)",
        [position, square, good],
    )
    return {"counts": True, "good": good, **explain(board, at, chess.COLOR_NAMES.index(me))}


def show_me(position, me):
    """Give me every piece in danger, with the reason for each."""
    board = chess.Board(position)
    return [
        {"square": chess.square_name(at), **explain(board, at, chess.COLOR_NAMES.index(me))}
        for at in find_loose_pieces(board)
    ]


def explain(board, at, me):
    """Say who attacks a piece and who protects it. The arrows point from them to the piece."""
    mine = board.color_at(at) == me
    owner, enemy = ("your", "their") if mine else ("their", "your")
    piece = f"{owner} {piece_name(board, at)} on {chess.square_name(at)}"

    if not attackers(board, at):
        return {"reason": f"Nothing attacks {piece}.", "arrows": []}
    if not protectors(board, at):
        helpers = attackers(board, at)
        reason = f"{who(board, helpers, enemy, 'attacks')} {piece}, and nothing protects it."
    else:
        helpers = protectors(board, at)
        reason = f"{who(board, helpers, owner, 'protects')} {piece}."
    return {"reason": sentence_case(reason), "arrows": [arrow(helper, at) for helper in helpers]}


def who(board, squares, whose, does):
    """Like "your knight attacks", or "your knight and pawn attack"."""
    names = join([which_piece(board, square) for square in squares])
    return f"{whose} {names} {does if len(squares) == 1 else does.removesuffix('s')}"


def sentence_case(text):
    return text[0].upper() + text[1:]
