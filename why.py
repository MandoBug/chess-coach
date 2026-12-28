"""Say why a move was good or bad, using only things that are true on the board."""

import chess

VALUE = {
    chess.PAWN: 1,
    chess.KNIGHT: 3,
    chess.BISHOP: 3,
    chess.ROOK: 5,
    chess.QUEEN: 9,
    chess.KING: 100,
}


def why_good(board, move, line):
    """Explain a good move. The line is what Stockfish expects to happen after it."""
    after = play(board, move)
    reasons = good_for_me(board, after, move) + what_it_does(board, after, move)
    more_moves = count_to_checkmate(after, line)
    if more_moves:
        reasons.append(f"leads to checkmate in {count_moves(more_moves)}")

    if reasons:
        return sentence(join(reasons))
    if len(line) > 1:
        plan = in_words(play(after, line[0]), line[1])
        return f"Nothing big right away. The plan is {plan} next."
    return "Nothing big right away. It just gives you a better game."


def why_bad(board, move, line, missed_checkmate_in=None):
    """Explain a move I should not have played, with what they can do about it."""
    if missed_checkmate_in:
        return f"You had checkmate in {count_moves(missed_checkmate_in)}, and this let it go."

    said = []
    if line:
        after, reply = play(board, move), line[0]
        said += what_i_left(board, after, move, reply.to_square)
        said += what_they_do(after, reply, line[1:])
    return " ".join(said) or "Nothing goes wrong right away. You just missed something better."


def good_for_me(board, after, move):
    """List the problems of mine that this move fixes."""
    does = []
    if can_checkmate(board, after.turn) and not can_checkmate(after, after.turn):
        does.append("stops a checkmate")
    saved = [
        piece_name(board, square)
        for square in chess.SquareSet(board.occupied_co[board.turn])
        if in_danger(board, square)
        and not in_danger(after, move.to_square if square == move.from_square else square)
    ]
    if saved:
        does.append(f"gets your {join(saved)} out of danger")
    return does


def what_it_does(board, after, move, theirs="their"):
    """List what a move does to the other side, like "gives check"."""
    if after.is_checkmate():
        return ["is checkmate"]

    does = []
    if board.is_capture(move):
        does.append(f"takes {theirs} {what_it_takes(board, after, move)}")
    if move.promotion:
        does.append(f"makes a new {chess.piece_name(move.promotion)}")
    if after.is_check():
        does.append("gives check")
    elif can_checkmate(after, board.turn):
        does.append("threatens checkmate")
    targets = [
        piece_name(after, square)
        for square in after.attacks(move.to_square)
        if after.color_at(square) == after.turn
        and in_danger(after, square)
        and not in_danger(board, square)
    ]
    if targets:
        does.append(f"goes after {theirs} {join(targets)}")
    return does


def what_it_takes(board, after, move):
    """Name the piece this move takes, and what it costs."""
    taken = chess.PAWN if board.is_en_passant(move) else board.piece_type_at(move.to_square)
    taker = board.piece_type_at(move.from_square)
    if wins_by_taking(after, move.to_square, after.turn) == 0:
        return f"{chess.piece_name(taken)} for free"
    if VALUE[taken] - VALUE[taker] > 1:
        return f"{chess.piece_name(taken)} for a {chess.piece_name(taker)}"
    return chess.piece_name(taken)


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


# Words


def in_words(board, move):
    """Say a move the way I would, like "queen takes f3"."""
    if board.is_castling(move):
        return "castling"
    verb = "takes" if board.is_capture(move) else "to"
    return f"{piece_name(board, move.from_square)} {verb} {chess.square_name(move.to_square)}"


def piece_name(board, square):
    return chess.piece_name(board.piece_type_at(square))


def count_moves(count):
    return "1 move" if count == 1 else f"{count} moves"


def join(words):
    """["a", "b", "c"] is "a, b and c"."""
    return " and ".join(filter(None, [", ".join(words[:-1]), words[-1]]))


def sentence(words):
    return f"{words[0].upper()}{words[1:]}."
