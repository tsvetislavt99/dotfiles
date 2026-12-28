#!/usr/bin/env bash
# At login: PC usage widgets and Discord on the vertical monitor.
# Where Discord opens is set in config.conf. Safe to run again.
here=$(dirname "$(readlink -f "$0")")
pgrep -f "$here/pc-widgets.py" >/dev/null || setsid -f "$here/pc-widgets.py" >/dev/null 2>&1
pgrep -xi discord >/dev/null || setsid -f discord >/dev/null 2>&1
