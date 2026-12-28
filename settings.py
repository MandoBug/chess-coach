"""What I picked in the app, so every device I use looks the same."""


def look(db):
    """Return the look I picked last, or None if I never picked one."""
    row = db.execute("SELECT value FROM settings WHERE name = 'look'").fetchone()
    return row and row[0]


def save_look(db, look):
    """Save my pick over the old one. Whatever comes in last wins."""
    db.execute(
        """
        INSERT INTO settings (name, value) VALUES ('look', %s)
        ON CONFLICT (name) DO UPDATE SET value = EXCLUDED.value
        """,
        [look],
    )
