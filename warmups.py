"""Does warming up help? Save every warm-up, and compare the games after one with the others."""

from datetime import timedelta

import stats

# A game counts as "after a warm-up" if it ended at most this long after one.
LASTS = timedelta(hours=1)


def save(db):
    """Remember that I just finished a warm-up."""
    db.execute("INSERT INTO warm_ups DEFAULT VALUES")


def compare(db):
    """Count my wins with a warm-up and without one.

    Only the games since my first warm-up. I was newer at chess in the older ones,
    so they would make the warm-up look better than it is.
    """
    warm_ups = [
        finished_at
        for (finished_at,) in db.execute("SELECT finished_at FROM warm_ups ORDER BY finished_at")
    ]
    with_one, without_one = [], []
    for game in stats.my_stats(db)["games"]:
        played_on = game["played_on"]
        if any(finished <= played_on <= finished + LASTS for finished in warm_ups):
            with_one.append(game)
        elif warm_ups and played_on > warm_ups[0]:
            without_one.append(game)
    return {
        "warm_ups": len(warm_ups),
        "with_one": count_wins(with_one),
        "without_one": count_wins(without_one),
    }


def count_wins(games):
    return {"games": len(games), "won": sum(game["result"] == "won" for game in games)}
