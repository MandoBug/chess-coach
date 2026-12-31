"""The API. This is the only way the web page can reach the data."""

from pathlib import Path
from typing import Annotated, Literal

import httpx2
import psycopg
from fastapi import Depends, FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import AfterValidator, BaseModel, Field

import bugs
import danger
import database
import getter
import insights
import lessons
import practice
import review
import settings
import stats
import warmups

app = FastAPI(title="Chess Coach")

# The finished web page. It only exists after "npm run build", like in the image.
WEB_PAGE = Path(__file__).parent / "web" / "dist"


def open_database():
    with database.connect() as db:
        yield db


# "function" means it saves before the page gets its answer. The normal way is after,
# and then the page could ask again too fast and still get the old numbers.
Database = Annotated[psycopg.Connection, Depends(open_database, scope="function")]


def open_chess_com():
    with getter.open_chess_com() as chess_com:
        yield chess_com


ChessCom = Annotated[httpx2.Client, Depends(open_chess_com)]


class Try(BaseModel):
    """A move as from and to, like e2e4."""

    move: str


def is_a_lesson(id):
    if id not in (None, practice.WARM_UP, *lessons.LESSONS):
        raise ValueError("There is no such lesson.")
    return id


# The lesson I'm in, or "warm-up", or nothing if I'm just doing puzzles.
InLesson = Annotated[str | None, AfterValidator(is_a_lesson)]


class Moves(BaseModel):
    """All my moves in a puzzle so far. The last one is new."""

    moves: list[str] = Field(min_length=1, max_length=50)
    lesson: InLesson = None


class DangerBoard(BaseModel):
    """A board I'm looking at. The server remembers nothing, so the page sends it back."""

    position: str = Field(max_length=100)
    me: Literal["white", "black"]


class Tap(DangerBoard):
    """One piece I tapped, like c4."""

    square: str = Field(pattern="^[a-h][1-8]$")


class Pick(BaseModel):
    """The look I picked, like block-world."""

    look: str = Field(max_length=50)


@app.get("/health")
def health():
    """Say which parts are working, so a broken one is easy to spot."""
    return {
        "api": "up",
        "database": "up" if database.is_up() else "down",
    }


@app.get("/bugs/next")
def get_next_bug(db: Database):
    """Give me a bug to fix. The answer is never in here."""
    return {"bug": bugs.next_bug(db), "games_processing": count_processing(db)}


def count_processing(db):
    return db.execute(
        "SELECT count(*) FROM games WHERE status IN ('waiting', 'checking')"
    ).fetchone()[0]


@app.get("/bugs/fixed")
def get_fixed(db: Database):
    """Tell me how many bugs I fixed so far."""
    return {"count": bugs.count_fixed(db)}


@app.get("/bugs/warm-up")
def get_fixed_bug(db: Database):
    """Give me a bug I already fixed, or nothing if I have none yet."""
    return {"bug": bugs.fixed_bug(db), "games_processing": count_processing(db)}


@app.get("/bugs/{bug_id}")
def get_bug(bug_id: int, db: Database):
    """Give me one certain bug, like when I come from a game review. Also without the answer."""
    bug = bugs.one_bug(db, bug_id)
    if bug is None:
        raise HTTPException(404, "There is no such bug.")
    return {"bug": bug, "games_processing": count_processing(db)}


@app.post("/bugs/{bug_id}/solves")
def try_to_fix(bug_id: int, attempt: Try, db: Database):
    """Save my try and tell me if it was right."""
    result = bugs.try_move(db, bug_id, attempt.move)
    if result is None:
        raise HTTPException(404, "There is no such bug, or that move is not possible.")
    return result


@app.post("/bugs/{bug_id}/show-me")
def show_me(bug_id: int, db: Database):
    """Give up and see the answer, but only after 3 wrong tries today."""
    answer = bugs.show_me(db, bug_id)
    if answer is None:
        raise HTTPException(409, "Try a few more times first.")
    return answer


@app.get("/puzzles/next")
def get_next_puzzle(db: Database, lesson: InLesson = None):
    """Give me a puzzle near my level, or one for a lesson or the warm-up. Never the answer."""
    return {"puzzle": practice.next_puzzle(db, lesson)}


@app.post("/puzzles/{puzzle_id}/moves")
def try_puzzle(puzzle_id: str, tried: Moves, db: Database):
    """Check my newest move, and play their reply if there is more to find."""
    answer = practice.try_moves(db, puzzle_id, tried.moves, tried.lesson)
    if answer is None:
        raise HTTPException(404, "No such puzzle, or that move is not possible.")
    return answer


@app.post("/puzzles/{puzzle_id}/show-me")
def show_puzzle(puzzle_id: str, db: Database):
    """Give me the answer, but only after I tried."""
    answer = practice.show_me(db, puzzle_id)
    if answer is None:
        raise HTTPException(409, "Try it first.")
    return answer


@app.post("/warm-ups")
def finish_warm_up(db: Database):
    """Save that I warmed up, and show me how my games go with and without one."""
    warmups.save(db)
    return warmups.compare(db)


@app.get("/lessons")
def get_lessons(db: Database):
    """List the lessons, and how far I am in each."""
    return {"lessons": practice.my_lessons(db), "level": practice.my_level(db)}


@app.get("/lessons/{lesson_id}")
def get_lesson(lesson_id: str, db: Database):
    """Give me the boards and the words of one lesson."""
    lesson = practice.one_lesson(db, lesson_id)
    if lesson is None:
        raise HTTPException(404, "There is no such lesson.")
    return lesson


@app.get("/danger/next")
def get_danger_board(db: Database):
    """Give me a board with something in danger. It only says how many, not where."""
    return {"board": danger.next_board(db)}


@app.post("/danger/taps")
def tap_a_piece(tap: Tap, db: Database):
    """Tell me if the piece I tapped is in danger, and why."""
    try:
        answer = danger.tap(db, tap.position, tap.square, tap.me)
    except ValueError as problem:
        raise HTTPException(422, "That is not a chess position.") from problem
    if answer is None:
        raise HTTPException(404, "There is no piece on that square.")
    return answer


@app.post("/danger/show-me")
def show_danger(board: DangerBoard):
    """Show me every piece in danger."""
    try:
        return {"pieces": danger.show_me(board.position, board.me)}
    except ValueError as problem:
        raise HTTPException(422, "That is not a chess position.") from problem


@app.get("/games")
def get_games(db: Database):
    """List all my games, newest first."""
    return {"games": review.my_games(db)}


@app.post("/games/check")
def check_for_new_games(chess_com: ChessCom, db: Database):
    """Ask Chess.com for new games right now. The checker does the rest."""
    try:
        return {"new": getter.get_new_games(chess_com, db)}
    except httpx2.HTTPError as problem:
        raise HTTPException(502, "Chess.com did not answer.") from problem


@app.get("/games/{game_id}")
def get_review(game_id: str, db: Database):
    """Go through one game: how my chances changed, and every move worth a look."""
    found = review.review(db, game_id)
    if found is None:
        raise HTTPException(404, "No such game, or it is not checked yet.")
    return found


@app.get("/insights")
def get_insights(db: Database):
    """Show me where my mistakes and my time go."""
    return insights.about_my_games(db)


@app.get("/stats")
def get_stats(db: Database):
    """Show me my rating after every game, and how each one ended."""
    return stats.my_stats(db)


@app.get("/look")
def get_look(db: Database):
    """Tell me which look I picked last, on any device."""
    return {"look": settings.look(db)}


@app.put("/look")
def save_look(pick: Pick, db: Database):
    """Save the look I picked."""
    settings.save_look(db, pick.look)
    return pick


# Last, so the page only gets the addresses that nothing above has taken.
if WEB_PAGE.exists():
    app.mount("/", StaticFiles(directory=WEB_PAGE, html=True))
