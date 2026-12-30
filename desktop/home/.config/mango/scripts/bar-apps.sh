#!/usr/bin/env bash
# Apps that start at login and show an icon in the bar. Safe to run again.
# Remove a line to stop that app from starting.
start() { pgrep -u "$UID" -f "$1" >/dev/null || setsid -f "${@:2}" >/dev/null 2>&1; }

# Icons only appear if the bar is ready before the app starts
for _ in {1..75}; do
  busctl --user status org.kde.StatusNotifierWatcher >/dev/null 2>&1 && break
  sleep 0.2
done

start '(^|/)xembedsniproxy' xembedsniproxy # shows icons of Windows apps such as Battle.net
start '/vesktop( |$)' vesktop # Discord, with the theme in ~/.config/vesktop/themes
start 'arch-update-tray' arch-update --tray
start '(^|/)openrgb( |$)' openrgb --startminimized
start 'Battle\.net\.exe' lutris lutris:rungameid/1
