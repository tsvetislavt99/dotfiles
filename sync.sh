#!/usr/bin/env bash
# Copy the live configs into this repo. Review with "git diff" before committing.
set -euo pipefail
repo=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$repo/config"/{fish,caelestia,zed} "$repo/bin" "$repo/wallpapers" "$repo/share"/{applications,caelestia-mango}
for d in mango waybar rofi swaync swaylock dunst ghostty fastfetch; do
  rm -rf "${repo:?}/config/$d"
  cp -r "$HOME/.config/$d" "$repo/config/$d"
done
cp "$HOME/.config/starship.toml" "$repo/config/starship.toml"
cp "$HOME/.config/fish/config.fish" "$repo/config/fish/config.fish"
cp "$HOME/.config/caelestia/shell.json" "$repo/config/caelestia/"
cp "$HOME/.config/zed/settings.json" "$repo/config/zed/"
for b in claude-statusline desktop-look caelestia-build caelestia-shell caelestia-colors ink-icons xdg-open open-file md-preview; do
  cp "$HOME/.local/bin/$b" "$repo/bin/$b"
done
cp "$HOME/.local/share/applications/md-preview.desktop" "$repo/share/applications/"
cp "$HOME/.local/share/caelestia-mango/local-changes.patch" "$repo/share/caelestia-mango/"
cp "$HOME/Pictures/Wallpapers/forest-hills.png" "$repo/wallpapers/"
find "$repo/config" -name '*.bak' -delete
# Keep the home folder path out of the repo
grep -rlIZ "$HOME" "$repo/config" "$repo/bin" "$repo/share" | xargs -0 -r sed -i "s|$HOME|%HOME%|g"
