"""Say why a move was good or bad, using only things that are true on the board."""

import chess

from checkmate import show_checkmate, why_checkmate
from words import (
    arrow,
    count_moves,
    in_words,
    join,
    piece_name,
    pieces_in_words,
    sentence,
)

VALUE = {
    chess.PAWN: 1,
    chess.KNIGHT: 3,
    chess.BISHOP: 3,
    chess.ROOK: 5,
    chess.QUEEN: 9,
    chess.KING: 100,
}


# How a reason starts when a good move has no big effect yet.
QUIET = "Nothing big right away."


def why_good(board, move, line):
    """Explain a good move. The line is what should happen after it."""
    after = play(board, move)
    if after.is_checkmate():
        return f"Checkmate. {why_checkmate(after)}"

    gives_up = what_i_give_up(board, after, move, line)
    reasons = gives_up + good_for_me(board, after, move) + what_it_does(board, after, move)
    if after.legal_moves.count() == 1:
        reasons.append("leaves them only one move")
    more_moves = count_to_checkmate(after, line)
    if more_moves:
        reasons.append(f"leads to checkmate in {count_moves(more_moves)}")

    said = sentence(join(reasons)) if reasons else QUIET
    needs_a_plan = gives_up or reasons in ([], ["gives check"])
    if needs_a_plan and len(line) > 1:
        plan = in_words(play(after, line[0]), line[1])
        return f"{said} The plan is {plan} next."
    return said if reasons else f"{said} It just gives you a better game."


def what_to_point_at(board, move):
    """Return arrows for a good move: what covers the king, or the pieces it goes after."""
    after = play(board, move)
    if after.is_checkmate():
        return show_checkmate(after)
    direct, _ = new_targets(board, after, move)
    return [arrow(move.to_square, target) for target in direct]


def why_bad(board, move, line, missed_checkmate_in=None):
    """Explain a move I should not have played, with what they can do about it."""
    if missed_checkmate_in:
        return f"You had checkmate in {count_moves(missed_checkmate_in)}, and this let it go."

    said = their_answer(board, move, line)
    if said:
        return " ".join(said)
    lost = what_i_lose(board, [move, *line])
    if lost:
        return f"Nothing goes wrong right away, but a few moves later you lose {lost}."
    return "Nothing goes wrong right away. You just missed something better."


def point_at_their_answer(board, move, line):
    """Return an arrow for their best answer, but only if the words talk about it."""
    if not their_answer(board, move, line):
        return []
    return [arrow(line[0].from_square, line[0].to_square)]


def their_answer(board, move, line):
    """Say what I left in danger, and what their best answer does. Empty if it's a quiet one."""
    if not line:
        return []
    after, reply = play(board, move), line[0]
    after.clear_stack()  # Taking back is only worth saying about my own moves.
    return [
        *what_i_left(board, after, move, reply.to_square),
        *what_they_do(after, reply, line[1:]),
    ]


def what_goes_wrong(board, move):
    """Say what a wrong try does to me, if it is easy to see. Never a hint about the answer."""
    after = play(board, move)
    if can_checkmate(after, after.turn):
        return "That lets them checkmate you."
    lost = [
        square
        for square in chess.SquareSet(after.occupied_co[board.turn])
        if in_danger(after, square)
        and not in_danger(board, move.from_square if square == move.to_square else square)
    ]
    return f"That puts your {pieces_in_words(after, lost)} in danger." if lost else None


def what_i_won(board, line):
    """Say what I get out of a puzzle in the end, like "a rook for a pawn". They move first."""
    mine, theirs = what_is_left_over(board, line, me=not board.turn)
    if worth(mine) <= worth(theirs):
        return None
    won = join([f"a {chess.piece_name(piece)}" for piece in mine])
    lost = join([f"a {chess.piece_name(piece)}" for piece in theirs]) if theirs else None
    return f"{won} for {lost}" if lost else won


def what_i_lose(board, line):
    """Say what a move of mine costs a few moves later, like "a knight"."""
    mine, theirs = what_is_left_over(board, line, me=board.turn)
    if theirs and worth(theirs) > worth(mine):
        return join([f"a {chess.piece_name(piece)}" for piece in theirs])
    return None


def what_is_left_over(board, line, me):
    """Add up what each side took, and cross out the even trades. Return mine and theirs."""
    taken = {chess.WHITE: [], chess.BLACK: []}
    for move in line:
        if move.promotion:
            return [], []  # The new queen matters more than any of this.
        if board.is_capture(move):
            taken[board.turn].append(what_is_on(board, move))
        board = play(board, move)
    # The line stops in the middle of a trade, or the game is over. Then this says nothing.
    if board.is_checkmate() or in_danger(board, line[-1].to_square):
        return [], []

    mine, theirs = taken[me], taken[not me]
    for piece in list(mine):
        same = next((other for other in theirs if VALUE[other] == VALUE[piece]), None)
        if same:
            mine.remove(piece)
            theirs.remove(same)
    return mine, theirs


def worth(pieces):
    return sum(VALUE[piece] for piece in pieces)


def what_i_give_up(board, after, move, line):
    """Say if I let them take a piece that is worth more than what this move takes."""
    they_take_it = line and line[0].to_square == move.to_square
    if not they_take_it or not in_danger(after, move.to_square):
        return []
    piece = board.piece_type_at(move.from_square)
    if board.is_capture(move) and VALUE[what_is_on(board, move)] >= VALUE[piece]:
        return []
    return [f"gives up your {chess.piece_name(piece)}"]


def good_for_me(board, after, move):
    """List the problems of mine that this move fixes."""
    does = []
    if can_checkmate(board, after.turn) and not can_checkmate(after, after.turn):
        does.append("stops a checkmate")
    saved = [
        square
        for square in chess.SquareSet(board.occupied_co[board.turn])
        if in_danger(board, square)
        and not in_danger(after, move.to_square if square == move.from_square else square)
    ]
    if saved:
        does.append(f"gets your {pieces_in_words(board, saved)} out of danger")
    return does


def what_it_does(board, after, move, theirs="their"):
    """List what a move does to the other side, like "gives check"."""
    if after.is_checkmate():
        return ["is checkmate"]

    does = []
    if takes_back(board, move):
        does.append(f"takes back {theirs} {chess.piece_name(what_is_on(board, move))}")
    elif board.is_capture(move):
        does.append(f"takes {theirs} {what_it_takes(board, after, move)}")
    if move.promotion:
        does.append(f"makes a new {chess.piece_name(move.promotion)}")
    elif is_one_step_from_queen(after, move):
        does.append("gets a pawn 1 step from a new queen")
    if after.is_check():
        does.append("gives check")
    elif can_checkmate(after, board.turn):
        does.append("threatens checkmate")
    direct, behind = new_targets(board, after, move)
    if direct:
        does.append(f"goes after {theirs} {pieces_in_words(after, direct)}")
    if behind:
        does.append(f"puts {theirs} {pieces_in_words(after, behind)} in danger")
    return does


def new_targets(board, after, move):
    """Find the pieces that a move puts in danger.

    Some are attacked by the piece that moved, and some by a piece that was behind it.
    """
    in_new_danger = [
        square
        for square in chess.SquareSet(after.occupied_co[after.turn])
        if in_danger(after, square) and not in_danger(board, square)
    ]
    attacked = after.attacks(move.to_square)
    direct = [square for square in in_new_danger if square in attacked]
    behind = [square for square in in_new_danger if square not in attacked]
    return direct, behind


def what_it_takes(board, after, move):
    """Name the piece this move takes, and what it costs."""
    taken = what_is_on(board, move)
    taker = board.piece_type_at(move.from_square)
    if wins_by_taking(after, move.to_square, after.turn) == 0:
        return f"{chess.piece_name(taken)} for free"
    if VALUE[taken] - VALUE[taker] > 1:
        return f"{chess.piece_name(taken)} for a {chess.piece_name(taker)}"
    return chess.piece_name(taken)


def what_is_on(board, move):
    """Return the kind of piece this move takes."""
    return chess.PAWN if board.is_en_passant(move) else board.piece_type_at(move.to_square)


def takes_back(board, move):
    """Did they just take something on this square? Only a board that remembers can tell."""
    if not board.move_stack or board.peek().to_square != move.to_square:
        return False
    before = board.copy(stack=1)
    return before.is_capture(before.pop())


def is_one_step_from_queen(after, move):
    square = move.to_square
    if after.piece_type_at(square) != chess.PAWN or chess.square_rank(square) not in (1, 6):
        return False
    mine = not after.turn
    almost_there = 6 if mine == chess.WHITE else 1
    can_be_taken = wins_by_taking(after, square, after.turn) > 0
    return chess.square_rank(square) == almost_there and not can_be_taken


def what_i_left(board, after, move, square):
    """Say if I left the piece on this square in danger, or put it there myself."""
    if after.color_at(square) != board.turn or not in_danger(after, square):
        return []
    piece = f"{piece_name(after, square)} on {chess.square_name(square)}"
    if square == move.to_square:
        return [f"It put your {piece} in danger."]
    if in_danger(board, square):
        return [f"Your {piece} was in danger, and this left it there."]
    return [f"It left your {piece} in danger."]


def what_they_do(board, reply, rest_of_line):
    """Say what their best answer does to me, if it does anything right away."""
    after = play(board, reply)
    does = what_it_does(board, after, reply, theirs="your")
    if count_to_checkmate(after, rest_of_line):
        does.append("leads to checkmate")
    if not does:
        return []
    takes = board.is_capture(reply) and not after.is_checkmate()
    who = f"their {piece_name(board, reply.from_square)}" if takes else in_words(board, reply)
    return [f"Then {who} {join(does)}."]


# What is true on the board


def in_danger(board, square):
    """Say if a piece can be won by taking it. Pawns and the king don't count here."""
    if board.piece_type_at(square) in (None, chess.PAWN, chess.KING):
        return False
    return wins_by_taking(board, square, not board.color_at(square)) > 0


def wins_by_taking(board, square, side):
    """Count what this side wins on a square, if both sides keep taking there.

    Each side takes with its cheapest piece, and stops when taking would lose something.
    """
    takers = [taker for taker in board.attackers(side, square) if can_take(board, taker, square)]
    if not takers:
        return 0
    cheapest = min(takers, key=lambda taker: VALUE[board.piece_type_at(taker)])
    taken = VALUE[board.piece_type_at(square)]
    after = board.copy(stack=False)
    after.set_piece_at(square, after.remove_piece_at(cheapest))
    return max(0, taken - wins_by_taking(after, square, not side))


def can_take(board, taker, square):
    """A king can't take a protected piece, and a pinned piece can't leave its line."""
    side = board.color_at(taker)
    if board.piece_type_at(taker) == chess.KING:
        return not board.is_attacked_by(not side, square)
    return square in board.pin(side, taker)


def can_checkmate(board, side):
    """Say if this side could checkmate right now, if it was their turn."""
    if board.turn != side:
        if board.is_check():
            return False
        board = board.copy(stack=False)
        board.turn = side
        board.ep_square = None
    return any(play(board, move).is_checkmate() for move in board.legal_moves)


def checkmate_in(board, move, line):
    """Return how many of my moves it takes to checkmate, counting this one, or None."""
    after = play(board, move)
    if after.is_checkmate():
        return 1
    more = count_to_checkmate(after, line)
    return more + 1 if more else None


def count_to_checkmate(board, line):
    """Return how many more moves I need, if the line ends with me giving checkmate."""
    for move in line:
        board = play(board, move)
    ends_with_my_move = len(line) % 2 == 0
    return len(line) // 2 if line and ends_with_my_move and board.is_checkmate() else None


def play(board, move):
    after = board.copy(stack=False)
    after.push(move)
    return after
