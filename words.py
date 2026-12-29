"""Say moves and pieces in plain words."""

from collections import Counter

import chess


def in_words(board, move):
    """Say a move the way I would, like "queen takes f3"."""
    if board.is_castling(move):
        return "castling"
    verb = "takes" if board.is_capture(move) else "to"
    return f"{piece_name(board, move.from_square)} {verb} {chess.square_name(move.to_square)}"


def piece_name(board, square):
    return chess.piece_name(board.piece_type_at(square))


def which_piece(board, square):
    """Like "rook", or "rook on a8" if that side has two of them."""
    piece = board.piece_at(square)
    name = piece_name(board, square)
    if len(board.pieces(piece.piece_type, piece.color)) == 1:
        return name
    return f"{name} on {chess.square_name(square)}"


def pieces_in_words(board, squares):
    """Like "queen", or "2 knights and rook"."""
    count = Counter(piece_name(board, square) for square in squares)
    return join([name if many == 1 else f"{many} {name}s" for name, many in count.items()])


def squares_in_words(squares):
    return join([chess.square_name(square) for square in squares])


def arrow(start, end):
    """Like "d8f8". The board on the page draws it."""
    return chess.square_name(start) + chess.square_name(end)


def count_moves(count):
    return "1 move" if count == 1 else f"{count} moves"


def join(words):
    """["a", "b", "c"] is "a, b and c"."""
    return " and ".join(filter(None, [", ".join(words[:-1]), words[-1]]))


def sentence(words):
    return f"{words[0].upper()}{words[1:]}."
