"""Every reason has to be true on the board. These are small positions I can check by eye."""

import chess

import why


def good(position, move, *line):
    return why.why_good(chess.Board(position), *moves(move, line))


def bad(position, move, *line, **missed):
    return why.why_bad(chess.Board(position), *moves(move, line), **missed)


def moves(move, line):
    return chess.Move.from_uci(move), [chess.Move.from_uci(next) for next in line]


# My first bug. My knight on f3 can be taken by their queen, and nothing protects it.
FIRST_BUG = "r2q1rk1/pp3ppp/2p2n2/2b5/B1N5/2N2n2/PPPP2PP/R1BQRK2 b - - 0 14"


def test_my_first_bug():
    assert bad(FIRST_BUG, "d8d4", "d1f3") == (
        "Your knight on f3 was in danger, and this left it there. "
        "Then their queen takes your knight for free."
    )
    assert good(FIRST_BUG, "f3h2", "f1e2") == (
        "Gets your knight out of danger, takes their pawn for free and gives check."
    )


def test_putting_my_own_piece_in_danger():
    # The queen goes right next to a pawn.
    assert bad("4k3/8/2p5/8/8/8/8/3QK3 w - - 0 1", "d1d5", "c6d5") == (
        "It put your queen on d5 in danger. Then their pawn takes your queen for free."
    )


def test_a_protected_piece_is_not_in_danger():
    # Their rook looks at my knight, but my pawn protects it.
    board = chess.Board("3rk3/8/8/3N4/4P3/8/8/4K3 w - - 0 1")
    assert not why.in_danger(board, chess.D5)
    board.remove_piece_at(chess.E4)
    assert why.in_danger(board, chess.D5)


def test_a_pinned_piece_protects_nothing():
    # The bishop on b4 pins my d2 pawn to my king, so the pawn can't take the knight on e3.
    board = chess.Board("4k3/8/8/8/1b6/4n3/3P4/4K3 w - - 0 1")
    assert not why.can_take(board, chess.D2, chess.E3)
    board.remove_piece_at(chess.B4)
    assert why.can_take(board, chess.D2, chess.E3)


def test_being_in_check_does_not_put_my_other_pieces_in_danger():
    # The rook on e8 gives check. The one on c8 looks at my knight, but my pawn protects it.
    assert "danger" not in good("2r1r2k/8/8/8/8/2N5/1P6/4K3 w - - 0 1", "e1f1")


def test_trades_and_bargains():
    trade = "4k3/8/2p5/3n4/8/2N5/8/4K3 w - - 0 1"
    assert good(trade, "c3d5") == "Takes their knight."
    rook_for_a_knight = "4k3/8/2p5/3r4/8/2N5/8/4K3 w - - 0 1"
    assert good(rook_for_a_knight, "c3d5") == "Takes their rook for a knight."


def test_a_fork():
    # The knight checks the king and attacks the queen.
    assert good("q3k3/1p6/8/3N4/8/8/8/4K3 w - - 0 1", "d5c7") == (
        "Gives check and goes after their queen."
    )


def test_checkmates():
    fools_mate = "rnbqkbnr/pppp1ppp/8/4p3/6P1/5P2/PPPPP2P/RNBQKBNR b KQkq - 0 2"
    assert good(fools_mate, "d8h4") == "Is checkmate."
    assert bad(fools_mate, "d7d6", missed_checkmate_in=1) == (
        "You had checkmate in 1 move, and this let it go."
    )
    # White lets the queen in.
    before = "rnbqkbnr/pppp1ppp/8/4p3/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2"
    assert bad(before, "g2g4", "d8h4") == "Then queen to h4 is checkmate."


def test_stopping_a_checkmate():
    # Their queen and bishop both look at f7.
    position = "r1bqkbnr/pppp1ppp/2n5/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR b KQkq - 3 3"
    assert good(position, "d8e7").startswith("Stops a checkmate")


def test_says_so_when_there_is_no_simple_reason():
    start = chess.STARTING_FEN
    assert good(start, "e2e4", "e7e5", "g1f3") == (
        "Nothing big right away. The plan is knight to f3 next."
    )
    assert bad(start, "a2a3", "e7e5") == (
        "Nothing goes wrong right away. You just missed something better."
    )
