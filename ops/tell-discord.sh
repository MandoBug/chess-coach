#!/bin/bash
# Sends me a message on Discord, like: ops/tell-discord.sh "Hello"

set -euo pipefail

# Anyone with this link can post in my channel, so it only lives on the box.
link=$(cat "$HOME/.config/chess-coach/discord-link")

curl --fail --silent --show-error --retry 5 --retry-all-errors \
  --data-urlencode "username=Chess Coach" \
  --data-urlencode "content=$1" \
  "$link"
