#!/usr/bin/env bash
# At login: PC usage widgets on the vertical monitor, then the apps with bar icons (Discord included).
# Where Discord opens is set in config.conf. Safe to run again.
here=$(dirname "$(readlink -f "$0")")
pgrep -f "$here/pc-widgets.py" >/dev/null || setsid -f "$here/pc-widgets.py" >/dev/null 2>&1
"$here/bar-apps.sh"
