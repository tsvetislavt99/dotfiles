#!/usr/bin/env bash
set -u

dir="${HOME}/Pictures/Screenshots"
mkdir -p "$dir"

case "${1:-area}" in
  area)
    f="$dir/screenshot_$(date +%Y-%m-%d_%H-%M-%S).png"
    g="$(slurp)" || exit 0
    [ -n "$g" ] || exit 0
    grim -g "$g" "$f" || exit 1
    wl-copy < "$f"
    notify-send -i "$f" "Screenshot saved" "$(basename "$f") (copied to clipboard)"
    ;;
  edit)
    g="$(slurp)" || exit 0
    [ -n "$g" ] || exit 0
    grim -g "$g" - | satty --filename - --copy-command wl-copy --early-exit \
      --output-filename "$dir/screenshot_%Y-%m-%d_%H-%M-%S.png"
    ;;
  full)
    f="$dir/screen_$(date +%Y-%m-%d_%H-%M-%S).png"
    grim "$f" || exit 1
    wl-copy < "$f"
    notify-send -i "$f" "Full screenshot saved" "$(basename "$f") (copied to clipboard)"
    ;;
  clip)
    g="$(slurp)" || exit 0
    [ -n "$g" ] || exit 0
    grim -g "$g" - | wl-copy
    notify-send "Screenshot copied" "Ready to paste"
    ;;
esac
