#!/usr/bin/env bash
pgrep -x 'hyprlock|swaylock' >/dev/null && exit 0
if command -v hyprlock >/dev/null; then
  hyprlock -c "$HOME/.config/mango/hyprlock.conf" --grace 0 && exit 0
fi
exec swaylock -f
