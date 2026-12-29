"""Who I am on Chess.com."""

import os

PLAYER = os.environ.get("PLAYER", "mandobug")

# Chess.com turns away programs that don't say who they are. Lichess gets told too, to be polite.
WHO_WE_ARE = f"chess-coach (player: {PLAYER}, contact: https://github.com/MandoBug/chess-coach)"
