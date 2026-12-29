"""Say why a checkmate is one: what stops the king on every square around it."""

import chess

from words import (
    arrow,
    piece_name,
    pieces_in_words,
    sentence,
    squares_in_words,
    which_piece,
)

# More letters than this is too much to read, and a phone has no room for it.
MOST_LETTERS = 140
THE_REST = "The other squares are covered or blocked too."


def why_checkmate(board, winner="your", loser="their"):
    """Go around the king and say what covers or blocks each square."""
    king = board.king(board.turn)
    blocked = around(king) & board.occupied_co[board.turn]
    covered = who_covers(board, king, around(king) - blocked)

    # The pieces that give check come first, then the ones that do the most.
    order = sorted(covered, key=lambda piece: (piece not in board.checkers(), -len(covered[piece])))

    said = why_check_stays(board, king, winner, loser)
    said += [what_it_does(board, piece, covered[piece], winner) for piece in order]
    if blocked:
        said.append(what_blocks(board, blocked, loser))
    return shorten([sentence(words) for words in said])


def shorten(sentences):
    """Leave out the last ones if it gets too long, but never the first one."""
    text = " ".join(sentences)
    while len(text) > MOST_LETTERS and len(sentences) > 1:
        sentences = sentences[:-1]
        text = " ".join([*sentences, THE_REST])
    return text


def show_checkmate(board):
    """Draw it: one arrow from each piece to every square it keeps the king away from."""
    king = board.king(board.turn)
    covered = who_covers(board, king, around(king) - board.occupied_co[board.turn])
    return [arrow(piece, square) for piece, squares in covered.items() for square in squares]


def around(king):
    return chess.SquareSet(chess.BB_KING_ATTACKS[king])


def who_covers(board, king, squares):
    """Find the fewest pieces that cover all of these squares, and which ones each covers."""
    # Take the king off first. He can't get away from a rook by stepping back.
    board = board.copy(stack=False)
    board.remove_piece_at(king)
    covers = {
        piece: board.attacks(piece) & squares
        for piece in chess.SquareSet(board.occupied_co[not board.turn])
    }
    found = {}
    while squares:
        busiest = max(covers, key=lambda piece: len(covers[piece] & squares))
        found[busiest] = covers[busiest] & squares
        squares -= covers[busiest]
    return found


def what_it_does(board, piece, squares, winner):
    """Like "your knight covers f7 and protects your queen"."""
    friends = squares & board.occupied_co[not board.turn]
    empty = squares - friends
    does = []
    if empty:
        does.append(f"covers {squares_in_words(empty)}")
    if friends:
        does.append(f"protects {winner} {pieces_in_words(board, friends)}")
    return f"{winner} {which_piece(board, piece)} {' and '.join(does)}"


def why_check_stays(board, king, winner, loser):
    """Say why nobody takes the piece that gives check, if it looks like somebody could."""
    if len(board.checkers()) > 1:
        return ["two pieces give check at once, so only the king could move"]
    checker = board.checkers().pop()
    pinned = board.attackers(board.turn, checker) - chess.SquareSet.from_square(king)
    return [
        f"{loser} {which_piece(board, piece)} can't take {winner} {piece_name(board, checker)}, "
        "because that would open up the king"
        for piece in pinned
    ]


def what_blocks(board, squares, loser):
    kinds = {piece_name(board, square) for square in squares}
    if len(squares) == 1:
        return f"{loser} own {kinds.pop()} blocks {squares_in_words(squares)}"
    pieces = f"{kinds.pop()}s" if len(kinds) == 1 else "pieces"
    return f"{loser} own {pieces} block {squares_in_words(squares)}"
