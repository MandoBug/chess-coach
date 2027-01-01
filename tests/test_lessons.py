"""Every word in a lesson has to be true on its board, and a lesson has to pick the right puzzles."""

import chess
import pytest
from fastapi.testclient import TestClient

import api
import lessons
from checkmate import show_checkmate

ALL_CARDS = [
    pytest.param(card, id=f"{id}-{number}")
    for id, lesson in lessons.LESSONS.items()
    for number, card in enumerate(lesson.cards, start=1)
]

# After h7h6, queen takes g7 is checkmate.
MATE_IN_1 = ("6k1/5ppp/5PQ1/8/8/8/8/4R1K1 b - - 0 1", ["h7h6", "g6g7"])
A_FORK = ("q3k3/1p6/8/3N4/8/8/8/4K3 b - - 0 1", ["b7b6", "d5c7"])


@pytest.fixture
def page(db):
    api.app.dependency_overrides[api.open_database] = lambda: db
    yield TestClient(api.app)
    api.app.dependency_overrides.clear()


def add_puzzle(db, id, puzzle=MATE_IN_1, rating=500, themes=("mateIn1",)):
    position, moves = puzzle
    db.execute(
        "INSERT INTO puzzles VALUES (%s, %s, %s, %s, %s)",
        [id, position, moves, rating, list(themes)],
    )


def next_id(page, lesson="every-check"):
    puzzle = page.get("/puzzles/next", params={"lesson": lesson}).json()["puzzle"]
    return puzzle and puzzle["id"]


def play(page, id, move, lesson="every-check"):
    answer = page.post(f"/puzzles/{id}/moves", json={"moves": [move], "lesson": lesson})
    return answer.json()


# The boards and the words


@pytest.mark.parametrize("card", ALL_CARDS)
def test_every_board_is_possible_and_every_arrow_too(card):
    board = chess.Board(card.position)
    assert board.is_valid()
    if card.move:
        board.push(board.parse_uci(card.move))  # Fails if the move is not allowed.
    # Also look past the king, since he can't get away from a rook by stepping back.
    no_king = board.copy()
    no_king.remove_piece_at(board.king(board.turn))
    for arrow in card.arrows.split():
        start, end = chess.parse_square(arrow[:2]), chess.parse_square(arrow[2:])
        assert end in board.attacks(start) | no_king.attacks(start)


@pytest.mark.parametrize("card", ALL_CARDS)
def test_the_words_fit_on_a_phone(card):
    assert len(card.words) <= 145
    assert len(card.hint) <= 145


@pytest.mark.parametrize("lesson", lessons.LESSONS.values(), ids=lessons.LESSONS)
def test_after_i_find_a_move_the_next_card_goes_on_from_there(lesson):
    for card, following in zip(lesson.cards, lesson.cards[1:], strict=False):
        if card.find:
            board = chess.Board(card.position)
            board.push_uci(card.move)
            assert card.hint
            shows_my_move = (board.fen(), card.find)
            board.push(board.parse_uci(card.find))  # Fails if the move is not allowed.
            shows_their_answer = (board.fen(), following.move)
            assert (following.position, following.move) in (shows_my_move, shows_their_answer)


def test_there_are_four_checks_and_the_first_three_have_a_way_out():
    board = chess.Board(lessons.FOUR_CHECKS)
    checks = {move.uci() for move in board.legal_moves if board.gives_check(move)}
    first, blocked, taken, runs, checkmate = lessons.LESSONS["every-check"].cards
    assert checks == set(first.arrows.split())
    assert checks == {blocked.move, taken.move, runs.move, checkmate.move}

    # In the first three, the arrow is the only thing they can do.
    for card in (blocked, taken, runs):
        after = board.copy()
        after.push_uci(card.move)
        assert [answer.uci() for answer in after.legal_moves] == [card.arrows]

    board.push_uci(checkmate.move)
    assert board.is_checkmate()
    assert checkmate.arrows.split() == show_checkmate(board)


@pytest.mark.parametrize("card", ALL_CARDS)
def test_it_only_says_checkmate_when_it_is_one(card):
    board = chess.Board(card.position)
    if card.move:
        board.push_uci(card.move)
    says_so = "is checkmate" in card.words or card.title.endswith("checkmate.")
    assert board.is_checkmate() == says_so


def test_the_helper_makes_the_difference():
    with_helper, without = chess.Board(lessons.WITH_BISHOP), chess.Board(lessons.NO_BISHOP)
    for board in (with_helper, without):
        board.push_uci("h5h7")
    assert with_helper.is_checkmate()
    assert [move.uci() for move in without.legal_moves] == ["g8h7"]


def test_the_back_row_lesson_is_right_about_the_trade_and_the_pawn():
    board = chess.Board(lessons.GUARDED_ROW)
    board.push_uci("d2d8")
    assert [move.uci() for move in board.legal_moves] == ["a8d8"]
    board.push_uci("a8d8")
    assert board.board_fen() == chess.Board(lessons.AFTER_THE_TRADE).board_fen()

    # If I just wait, their rook is checkmate on d1. After h3 my king gets out.
    for my_move, checkmate in (("0000", True), ("h2h3", False)):
        board = chess.Board(lessons.MY_OWN_ROW)
        board.push_uci(my_move)
        board.push_uci("d8d1")
        assert board.is_checkmate() == checkmate


def test_the_ladder_lesson_is_right_about_the_wall():
    board = chess.Board(lessons.WALL)
    board.push_uci("b1b7")
    assert all(chess.square_rank(move.to_square) == 7 for move in board.legal_moves)
    board.push_uci("e7e8")
    assert board.board_fen() == chess.Board(lessons.LAST_ROW).board_fen()

    too_close = chess.Board(lessons.TOO_CLOSE)
    too_close.push(chess.Move.null())
    assert chess.Move.from_uci("b7a6") in too_close.legal_moves


def test_the_first_check_leaves_only_one_move():
    board = chess.Board(lessons.NOT_YET)
    board.push_uci("e2e8")
    assert [move.uci() for move in board.legal_moves] == ["g8h7"]
    board.push_uci("g8h7")
    assert board.board_fen() == chess.Board(lessons.NOW).board_fen()


@pytest.mark.parametrize(
    ("position", "is_one"),
    [
        ("R3k3/1R6/8/8/8/8/8/6K1 b - - 0 1", True),
        ("Q3k3/1R6/8/8/8/8/8/6K1 b - - 0 1", True),
        # The same thing sideways, on the h file.
        ("8/8/8/7k/8/8/6R1/1K5R b - - 0 1", True),
        # His own pawns are the wall here, so it's the back row and not a ladder.
        ("3R2k1/5ppp/8/8/8/8/8/6K1 b - - 0 1", False),
        # My king is the wall here.
        ("R3k3/8/4K3/8/8/8/8/8 b - - 0 1", False),
    ],
)
def test_knows_a_ladder(position, is_one):
    board = chess.Board(position)
    assert board.is_checkmate()
    assert lessons.is_a_ladder(board) == is_one


def who_can_take(position, move, square):
    """After this move, which of their moves take something on this square?"""
    board = chess.Board(position)
    board.push_uci(move)
    target = chess.parse_square(square)
    return [answer.uci() for answer in board.legal_moves if answer.to_square == target]


def test_the_free_piece_is_really_free():
    assert who_can_take(lessons.ALONE, "c3d5", "d5") == []
    assert who_can_take(lessons.PROTECTED, "c3d5", "d5") == ["c6d5"]


def test_my_bishop_is_alone_until_the_pawn_moves():
    board = chess.Board(lessons.MY_BISHOP_ALONE)
    assert board.is_attacked_by(chess.BLACK, chess.E4)
    assert not board.is_attacked_by(chess.WHITE, chess.E4)
    board.push_uci("f2f3")
    assert board.is_attacked_by(chess.WHITE, chess.E4)


@pytest.mark.parametrize(("position", "move"), [("KNIGHT_FORK", "d5c7"), ("QUEEN_FORK", "d1d5")])
def test_after_the_fork_the_rook_is_always_mine(position, move):
    board = chess.Board(getattr(lessons, position))
    board.push_uci(move)
    assert board.is_check()
    take_the_rook = chess.Move.from_uci(move[2:] + "a8")
    for answer in list(board.legal_moves):
        board.push(answer)
        assert take_the_rook in board.legal_moves
        board.pop()


def test_nothing_can_take_the_pawn_that_forks():
    assert who_can_take(lessons.PAWN_FORK, "d2d4", "d4") == []


def test_the_pinned_knight_cant_move():
    board = chess.Board(lessons.PINNED_KNIGHT)
    board.push_uci("f4f5")
    assert board.is_pinned(chess.BLACK, chess.E6)
    assert all(move.from_square != chess.E6 for move in board.legal_moves)


def test_a_pinned_piece_protects_nothing():
    assert chess.C6 in chess.Board(lessons.BAD_GUARD).attackers(chess.BLACK, chess.E5)
    assert who_can_take(lessons.BAD_GUARD, "f3e5", "e5") == []


def test_castling_ends_the_pin():
    board = chess.Board(lessons.MY_KNIGHT_PINNED)
    assert all(move.from_square != chess.C3 for move in board.legal_moves)
    board.push_uci("e1g1")
    assert not board.is_pinned(chess.WHITE, chess.C3)


def test_the_fried_liver_tells_the_truth():
    board = chess.Board(lessons.after(lessons.START + " Bc4"))
    assert board.turn == chess.BLACK
    assert board.attackers(chess.BLACK, chess.F7) == chess.SquareSet([chess.E8])

    # In the trap their knight hits my queen and my rook.
    trap = chess.Board(lessons.after(lessons.TRAP + " Nxd5 Nxf7"))
    assert {chess.D8, chess.H8} <= set(trap.attacks(chess.F7))

    # When I take the knight that jumps to g5, nothing takes my queen.
    assert who_can_take(lessons.after(lessons.START + " Bc4 Bc5 Ng5"), "d8g5", "g5") == []


# The puzzles


def test_only_gives_puzzles_that_fit(page, db):
    add_puzzle(db, "fork1", A_FORK, themes=["fork"])
    assert next_id(page) is None
    add_puzzle(db, "mate1")
    assert next_id(page) == "mate1"


def test_finds_kinds_that_lichess_has_no_name_for(page, db):
    # A rook on the back row is a checkmate too, but not the kind this lesson is about.
    add_puzzle(db, "rook1", ("6k1/p4ppp/8/8/8/8/5PPP/3R2K1 b - - 0 1", ["a7a6", "d1d8"]))
    assert next_id(page, "queen-and-helper") is None
    add_puzzle(db, "queen1")
    assert next_id(page, "queen-and-helper") == "queen1"


def test_they_are_a_bit_easier_than_my_level(page, db):
    add_puzzle(db, "hard1", rating=600)
    add_puzzle(db, "easy1", rating=500)
    assert next_id(page) == "easy1"


def test_only_a_right_first_try_counts(page, db):
    add_puzzle(db, "mate1")
    add_puzzle(db, "mate2")
    assert play(page, "mate1", "g6g7")["found"] == 1

    assert play(page, "mate2", "g6g5")["found"] == 1
    assert play(page, "mate2", "g6g7")["found"] == 1
    [lesson, *_] = page.get("/lessons").json()["lessons"]
    assert (lesson["id"], lesson["found"], lesson["to_find"]) == ("every-check", 1, 5)
    assert page.get("/lessons/every-check").json()["found"] == 1


def test_lessons_do_not_move_my_level(page, db):
    add_puzzle(db, "mate1")
    add_puzzle(db, "mate2")
    assert play(page, "mate1", "g6g7")["level"] == 600
    normal = play(page, "mate2", "g6g7", lesson=None)
    assert normal["level"] > 600
    assert normal["found"] is None


def test_one_i_missed_in_a_lesson_comes_back_later(page, db):
    add_puzzle(db, "mate1")
    play(page, "mate1", "g6g5")
    assert next_id(page) is None  # Not in the lesson. It's always new ones there.
    db.execute("UPDATE puzzle_tries SET tried_at = tried_at - interval '3 days'")
    puzzle = page.get("/puzzles/next").json()["puzzle"]
    assert (puzzle["id"], puzzle["seen_before"]) == ("mate1", True)


def test_there_is_no_such_lesson(page, db):
    assert page.get("/lessons/juggling").status_code == 404
    assert page.get("/puzzles/next", params={"lesson": "juggling"}).status_code == 422
    answer = page.post("/puzzles/mate1/moves", json={"moves": ["g6g7"], "lesson": "juggling"})
    assert answer.status_code == 422
