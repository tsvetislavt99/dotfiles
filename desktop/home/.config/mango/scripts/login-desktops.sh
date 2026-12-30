#!/usr/bin/env bash
# At login, on the main monitor: a terminal on desktop 1 and Firefox on desktop 2.
# Only these first windows are placed. Ones opened later appear on the desktop in use.
# Battle.net goes to desktop 3 through a rule in config.conf.
monitor=${1:-DP-1}

ids() { mmsg get all-clients | python3 -c '
import json, sys
print(*(c["id"] for c in json.load(sys.stdin)["clients"] if c["appid"] == sys.argv[1]))' "$1"; }

# open <desktop> <app id> <command...>: starts the app and puts its window on that desktop
open() {
  local desktop=$1 app=$2 id
  [[ -n $(ids "$app") ]] && return # already open
  setsid -f "${@:3}" >/dev/null 2>&1
  for _ in {1..150}; do
    read -r id _ < <(ids "$app")
    [[ -n $id ]] && break
    sleep 0.1
  done
  [[ -n $id ]] && mmsg dispatch "tagcrossmon,$desktop,$monitor" "client,$id" >/dev/null
}

open 2 firefox firefox
open 1 com.mitchellh.ghostty ghostty
mmsg dispatch "viewcrossmon,1,$monitor" >/dev/null
