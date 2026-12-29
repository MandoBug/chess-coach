"""Why a checkmate is one. Every square around the king has to be explained."""

import chess

from checkmate import MOST_LETTERS, THE_REST, who_covers, why_checkmate


def explain(position):
    board = chess.Board(position)
    assert board.is_valid() and board.is_checkmate()
    return why_checkmate(board)


def test_the_knight_does_half_the_work():
    # My first puzzle on Dec 29.
    assert explain("3R2k1/6p1/8/6N1/1K6/4n3/r1P5/8 b - - 0 1") == (
        "Your rook covers f8 and h8. Your knight covers f7 and h7. Their own pawn blocks g7."
    )


def test_a_protected_queen():
    # The king could take the queen, if my pawn was not there.
    assert explain("6k1/5pQp/5P2/8/8/8/8/6K1 b - - 0 1") == (
        "Your queen covers f8 and h8. Your pawn protects your queen. Their own pawns block f7 and h7."
    )


def test_stuck_behind_their_own_pieces():
    assert explain("6rk/5Npp/8/8/8/8/8/6K1 b - - 0 1") == "Their own pieces block g7, h7 and g8."


def test_the_king_cant_hide_behind_himself():
    # Stepping back to h8 stays in line with the rook on a8.
    board = chess.Board("R5k1/1R6/8/8/8/8/8/6K1 b - - 0 1")
    covered = who_covers(board, chess.G8, chess.SquareSet([chess.F8, chess.H8]))
    assert covered == {chess.A8: chess.SquareSet([chess.F8, chess.H8])}


def test_a_pinned_piece_cant_help():
    # The rook on e7 could take my queen, but then my rook on e1 checks the king.
    said = explain("3bkb2/3prQ2/8/6N1/8/8/8/4R1K1 b - - 0 1")
    assert said.startswith(
        "Their rook can't take your queen, because that would open up the king."
    )


def test_two_checks_at_once():
    said = explain("3bkb2/3p1p2/3N4/8/8/8/8/4R1K1 b - - 0 1")
    assert said.startswith("Two pieces give check at once, so only the king could move.")


def test_never_too_much_to_read():
    # Five pieces and a pinned knight all help here.
    said = explain("2N4r/8/4knQ1/1P2p3/1bP2PB1/p1R4p/P2K1P1P/4R3 b - - 0 1")
    assert len(said) <= MOST_LETTERS
    assert said.endswith(THE_REST)
