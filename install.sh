#!/usr/bin/env bash
# Copy these configs into place. Existing files are backed up first.
set -euo pipefail
repo=$(cd "$(dirname "$0")" && pwd)
backup="$HOME/.mango-dotfiles-backup-$(date +%F_%H-%M-%S)"
put() {
  if [[ -e $2 ]]; then
    mkdir -p "$backup/$(dirname "${2#"$HOME"/}")"
    cp -p "$2" "$backup/${2#"$HOME"/}"
  fi
  mkdir -p "$(dirname "$2")"
  cp -p "$1" "$2"
  if grep -qI '%HOME%' "$2"; then sed -i "s|%HOME%|$HOME|g" "$2"; fi
}
cd "$repo/config"
while IFS= read -r -d '' f; do put "$repo/config/$f" "$HOME/.config/$f"; done < <(find . -type f -printf '%P\0')
put "$repo/bin/claude-statusline" "$HOME/.local/bin/claude-statusline"
put "$repo/wallpapers/forest-hills.png" "$HOME/Pictures/Wallpapers/forest-hills.png"
echo "Done. Log out and choose Mango on the login screen."
if [[ -d $backup ]]; then echo "Your old files are in $backup"; fi
