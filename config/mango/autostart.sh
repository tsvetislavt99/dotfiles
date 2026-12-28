#!/usr/bin/env bash
# Started once by Mango
awww-daemon &
waybar &
if command -v dunst >/dev/null; then dunst & else swaync & fi
/usr/lib/polkit-kde-authentication-agent-1 &
swayidle -w timeout 900 "$HOME/.config/mango/scripts/lock.sh" before-sleep "$HOME/.config/mango/scripts/lock.sh" &
for _ in {1..50}; do awww query >/dev/null 2>&1 && break; sleep 0.1; done
wall=$(cat "$HOME/.cache/mango/last-wallpaper" 2>/dev/null)
[[ -f $wall ]] || wall="$HOME/Pictures/Wallpapers/forest-shrine.png"
[[ -f $wall ]] || wall="$HOME/Pictures/Wallpapers/forest-hills.png"
awww img "$wall" --transition-type fade --transition-duration 1
