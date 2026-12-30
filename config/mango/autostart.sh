#!/usr/bin/env bash
# Started once by Mango
awww-daemon &
/usr/lib/polkit-kde-authentication-agent-1 &
for _ in {1..50}; do awww query >/dev/null 2>&1 && break; sleep 0.1; done
wall=$(cat "$HOME/.cache/mango/last-wallpaper" 2>/dev/null)
[[ -f $wall ]] || wall="$HOME/Pictures/Wallpapers/forest-shrine.png"
[[ -f $wall ]] || wall="$HOME/Pictures/Wallpapers/forest-hills.png"
awww img "$wall" --transition-type fade --transition-duration 1
"$HOME/.local/bin/desktop-look" start
