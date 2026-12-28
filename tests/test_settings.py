import settings


def test_no_look_picked_yet(db):
    assert settings.look(db) is None


def test_the_last_look_i_saved_wins(db):
    settings.save_look(db, "cherry-blossoms")
    settings.save_look(db, "block-world")

    assert settings.look(db) == "block-world"
    assert db.execute("SELECT count(*) FROM settings").fetchone()[0] == 1
