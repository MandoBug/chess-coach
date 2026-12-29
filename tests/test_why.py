"""Every reason has to be true on the board. These are small positions I can check by eye."""

import chess

import why


def good(position, move, *line):
    return why.why_good(*play(position, move, *line))


def bad(position, move, *line, **missed):
    return why.why_bad(*play(position, move, *line), **missed)


def play(position, *line):
    """Check that this could happen in a real game, or the test would prove nothing."""
    board = chess.Board(position)
    assert board.is_valid()
    moves = [chess.Move.from_uci(move) for move in line]
    after = board.copy()
    for move in moves:
        assert move in after.legal_moves
        after.push(move)
    return board, moves[0], moves[1:]


# My first bug. My knight on f3 can be taken by their queen, and nothing protects it.
FIRST_BUG = "r2q1rk1/pp3ppp/2p2n2/2b5/B1N5/2N2n2/PPPP2PP/R1BQRK2 b - - 0 14"


def test_my_first_bug():
    assert bad(FIRST_BUG, "d8d4", "d1f3") == (
        "Your knight on f3 was in danger, and this left it there. "
        "Then their queen takes your knight for free."
    )
    assert good(FIRST_BUG, "f3h2", "f1e2") == (
        "Gets your knight out of danger, takes their pawn for free, gives check "
        "and leaves them only one move."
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


def test_taking_back_is_not_free():
    # They took my queen on d5 first, so my pawn only takes theirs back.
    board = chess.Board("4k3/8/4p3/3q4/8/8/8/3QK3 w - - 0 1")
    board.push_uci("d1d5")
    assert why.why_good(board, chess.Move.from_uci("e6d5"), []) == "Takes back their queen."


def test_giving_up_a_piece_on_purpose():
    # Their rook has to take, and then nobody watches the back row.
    position = "3r2k1/5ppp/8/8/8/8/5PPP/1Q1R2K1 w - - 0 1"
    assert good(position, "b1b8", "d8b8", "d1d8", "b8d8") == (
        "Gives up your queen and threatens checkmate. The plan is rook to d8 next."
    )


def test_the_piece_behind_attacks_too():
    # My knight gets out of the way, and my rook looks at their queen.
    assert good("3q2k1/8/8/8/3N4/8/8/3RK3 w - - 0 1", "d4e6") == (
        "Goes after their queen."
    )
    assert good("3q2k1/8/8/8/3N4/8/8/3RK3 w - - 0 1", "d4b3") == (
        "Puts their queen in danger."
    )


def test_two_of_the_same_piece():
    fork = "4k3/8/r3r3/8/8/3N4/8/6K1 w - - 0 1"
    assert good(fork, "d3c5") == "Goes after their 2 rooks."


def test_almost_a_queen():
    assert good("8/8/1P6/8/8/6k1/8/6K1 w - - 0 1", "b6b7") == (
        "Gets a pawn 1 step from a new queen."
    )


def goes_wrong(position, move):
    board, wrong, _ = play(position, move)
    return why.what_goes_wrong(board, wrong)


def test_what_a_wrong_try_does_to_me():
    queen_near_a_pawn = "4k3/8/2p5/8/8/8/8/3QK3 w - - 0 1"
    assert goes_wrong(queen_near_a_pawn, "d1d5") == "That puts your queen in danger."
    assert goes_wrong(queen_near_a_pawn, "d1d2") is None

    # My rook was the only one watching the back row.
    back_row = "4r1k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1"
    assert goes_wrong(back_row, "a1a7") == "That lets them checkmate you."

    # My knight was already in danger. Saying that now would be a hint.
    assert goes_wrong(FIRST_BUG, "a7a6") is None


def won(position, *line):
    board, first, rest = play(position, *line)
    return why.what_i_won(board, [first, *rest])


def test_what_i_won_in_the_end():
    # Both rooks come off, and their bishop is left over.
    position = "3r2k1/8/8/3R4/8/8/2B1b3/6K1 b - - 0 1"
    assert won(position, "d8d5", "c2b3", "g8g7", "b3d5") is None
    assert won("6k1/8/8/8/8/3r4/2B5/6K1 b - - 0 1", "g8g7", "c2d3") == "a rook"
    rook_for_a_pawn = "6k1/8/8/8/3p4/4r3/3P4/6K1 b - - 0 1"
    assert won(rook_for_a_pawn, "g8g7", "d2e3", "d4e3", "g1f1") == "a rook for a pawn"


def test_what_it_costs_a_few_moves_later():
    # My knight is pinned to my king, so their pawn comes to take it next.
    position = "4r1k1/5p2/8/8/8/4N3/8/4K2R w - - 0 1"
    assert bad(position, "h1h2", "f7f5", "h2h1", "f5f4", "h1h2", "f4e3", "h2h1").startswith(
        "Nothing goes wrong right away, but a few moves later you lose a knight."
    )


def test_checkmates():
    fools_mate = "rnbqkbnr/pppp1ppp/8/4p3/6P1/5P2/PPPPP2P/RNBQKBNR b KQkq - 0 2"
    assert good(fools_mate, "d8h4") == (
        "Checkmate. Your queen covers f2. Their own pieces block d1, f1, d2 and e2."
    )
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


def arrows(position, move):
    board, right, _ = play(position, move)
    return why.what_to_point_at(board, right)


def test_points_at_what_the_words_mean():
    # A fork points at both. This one only attacks the queen, because kings don't count.
    assert arrows("q3k3/1p6/8/3N4/8/8/8/4K3 w - - 0 1", "d5c7") == ["c7a8"]
    assert arrows("4k3/8/r3r3/8/8/3N4/8/6K1 w - - 0 1", "d3c5") == ["c5a6", "c5e6"]
    # A checkmate points at every square the king can't go to.
    back_row = "6k1/5ppp/8/8/8/8/8/R5K1 w - - 0 1"
    assert arrows(back_row, "a1a8") == ["a8f8", "a8h8"]


def their_arrow(position, *line):
    return why.point_at_their_answer(*play(position, *line))


def test_points_at_their_answer_only_if_the_words_talk_about_it():
    # "Then queen to h4 is checkmate."
    lets_the_queen_in = "rnbqkbnr/pppp1ppp/8/4p3/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2"
    assert their_arrow(lets_the_queen_in, "g2g4", "d8h4") == ["d8h4"]
    # "Nothing goes wrong right away." An arrow here would only be a random line.
    assert their_arrow(chess.STARTING_FEN, "a2a3", "e7e5") == []
    assert their_arrow(chess.STARTING_FEN, "a2a3") == []
