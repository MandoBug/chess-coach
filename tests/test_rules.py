"""The rules I picked for what a bug is."""

from types import SimpleNamespace

from chess.engine import Cp, Mate, MateGiven

import rules


def turn(ply, before, after):
    return SimpleNamespace(ply=ply, before=before, after=after)


def test_only_my_2_worst_moves_are_bugs():
    turns = [turn(1, Cp(200), Cp(0)), turn(3, Cp(500), Cp(-200)), turn(5, Cp(100), Cp(-300))]
    assert all(rules.is_mistake(turn) for turn in turns)
    assert rules.find_bugs(turns) == {3: "worst move", 5: "worst move"}


def test_a_good_game_has_no_bugs():
    assert rules.find_bugs([turn(1, Cp(30), Cp(20)), turn(3, Cp(50), Cp(10))]) == {}


def test_a_game_i_never_moved_in_has_no_bugs():
    assert rules.find_bugs([]) == {}


def test_missing_a_quick_checkmate_is_a_bug_even_if_i_am_still_winning():
    assert rules.find_bugs([turn(7, Mate(2), Cp(1100))]) == {7: "missed checkmate"}


def test_missing_a_checkmate_far_away_is_not():
    assert rules.find_bugs([turn(7, Mate(6), Cp(1100))]) == {}


def test_getting_closer_to_checkmate_is_not_a_bug():
    assert rules.find_bugs([turn(7, Mate(2), Mate(1)), turn(9, Mate(1), MateGiven)]) == {}


def test_more_than_one_move_can_be_good():
    best = Cp(500)
    assert rules.is_good(Cp(500), best)
    assert rules.is_good(Cp(450), best)
    assert not rules.is_good(Cp(100), best)


def test_only_a_quick_checkmate_fixes_a_missed_checkmate():
    assert rules.is_good(Mate(2), Mate(1))
    assert not rules.is_good(Cp(1500), Mate(1))
