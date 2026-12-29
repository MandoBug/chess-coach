#!/bin/bash
# Saves the whole chess database to Google Drive.
# chess-backup.timer runs this every night on the box.

# Stop at the first thing that goes wrong.
set -euo pipefail

folder="$HOME/backups/chess"
backup="$folder/chess-$(date +%F).dump"
unfinished="$backup.unfinished"
drive="gdrive:homelab-backups/chess"

in_postgres() {
  kubectl exec --namespace chess postgres-0 -- "$@"
}

# Everything except the puzzles. There are thousands, and Lichess can send them again.
save_everything() {
  mkdir -p "$folder"
  in_postgres pg_dump --username chess --format custom --exclude-table-data puzzles chess > "$unfinished"
}

# A backup only counts if it opens. So open it in a spare database, every time.
check_it_opens() {
  in_postgres dropdb --username chess --if-exists backup_test
  in_postgres createdb --username chess backup_test
  kubectl exec --stdin --namespace chess postgres-0 -- \
    pg_restore --username chess --dbname backup_test --exit-on-error < "$unfinished"
  tries=$(in_postgres psql --username chess --dbname backup_test -At -c "SELECT count(*) FROM solves")
  in_postgres dropdb --username chess backup_test
}

save_everything
check_it_opens

# It gets its real name only now, so a broken backup never looks like a good one.
mv "$unfinished" "$backup"

# "copy" never deletes anything on Drive, even if I delete it here by mistake.
rclone copy "$folder" "$drive" --include "*.dump"

echo "Saved $(basename "$backup") with $tries tries in it."
