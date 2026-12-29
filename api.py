"""The API. This is the only way the web page can reach the data."""

from pathlib import Path
from typing import Annotated

import psycopg
from fastapi import Depends, FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import bugs
import database
import insights
import practice
import settings
import stats

app = FastAPI(title="Chess Coach")

# The finished web page. It only exists after "npm run build", like in the image.
WEB_PAGE = Path(__file__).parent / "web" / "dist"


def open_database():
    with database.connect() as db:
        yield db


# "function" means it saves before the page gets its answer. The normal way is after,
# and then the page could ask again too fast and still get the old numbers.
Database = Annotated[psycopg.Connection, Depends(open_database, scope="function")]


class Try(BaseModel):
    """A move as from and to, like e2e4."""

    move: str


class Moves(BaseModel):
    """All my moves in a puzzle so far. The last one is new."""

    moves: list[str] = Field(min_length=1, max_length=50)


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
    still_checking = db.execute(
        "SELECT count(*) FROM games WHERE status IN ('waiting', 'checking')"
    ).fetchone()[0]
    return {"bug": bugs.next_bug(db), "games_processing": still_checking}


@app.get("/bugs/fixed")
def get_fixed(db: Database):
    """Tell me how many bugs I fixed so far."""
    return {"count": bugs.count_fixed(db)}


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
def get_next_puzzle(db: Database):
    """Give me a puzzle near my level. The answer is never in here."""
    return {"puzzle": practice.next_puzzle(db)}


@app.post("/puzzles/{puzzle_id}/moves")
def try_puzzle(puzzle_id: str, tried: Moves, db: Database):
    """Check my newest move, and play their reply if there is more to find."""
    answer = practice.try_moves(db, puzzle_id, tried.moves)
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
