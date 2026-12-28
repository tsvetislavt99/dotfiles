#!/usr/bin/env bash
# Copy the live configs into this repo. Review with "git diff" before committing.
set -euo pipefail
repo=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$repo/config/fish" "$repo/bin" "$repo/wallpapers"
for d in mango waybar rofi swaync swaylock dunst ghostty fastfetch; do
  rm -rf "${repo:?}/config/$d"
  cp -r "$HOME/.config/$d" "$repo/config/$d"
done
cp "$HOME/.config/starship.toml" "$repo/config/starship.toml"
cp "$HOME/.config/fish/config.fish" "$repo/config/fish/config.fish"
cp "$HOME/.local/bin/claude-statusline" "$repo/bin/claude-statusline"
cp "$HOME/Pictures/Wallpapers/forest-hills.png" "$repo/wallpapers/"
find "$repo/config" -name '*.bak' -delete
# Keep the home folder path out of the repo
grep -rlIZ "$HOME" "$repo/config" "$repo/bin" | xargs -0 -r sed -i "s|$HOME|%HOME%|g"
