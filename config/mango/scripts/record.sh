#!/usr/bin/env bash
# Screen recording with desktop sound. The first run starts it, the second stops it.
# Drag to record an area, click to record that whole monitor, Escape to cancel.
set -u

dir="$HOME/Videos/Recordings"
recorder() { python3 "$HOME/.config/quickshell/caelestia/assets/mango_recorder.py" "$@"; }
field() { python3 -c 'import json, sys; print(json.load(sys.stdin).get(sys.argv[1], ""))' "$1"; }

state=$(recorder status) || exit 1
if [[ $(field running <<<"$state") == True ]]; then
  file=$(field path <<<"$state") pid=$(field pid <<<"$state")
  recorder stop >/dev/null
  # The file is complete once the recorder has closed
  for _ in {1..100}; do kill -0 "$pid" 2>/dev/null || break; sleep 0.1; done
  if [[ -s $file ]]; then
    notify-send -i video-x-generic "Recording saved" "$file"
  else
    notify-send -u critical "Recording failed" "No video was saved"
  fi
  exit
fi

pgrep -x slurp >/dev/null && exit # already choosing an area
area=$(slurp -o -f '%wx%h+%x+%y') || exit 0
[[ -n $area ]] || exit 0
notify-send -t 1500 -i video-x-generic "Recording starts in 2 seconds" "Alt+Shift+6 stops it"
sleep 2.2 # so the message is gone before the video starts
error=$(recorder start --sound --region "$area" --destination "$dir/recording_$(date +%Y-%m-%d_%H-%M-%S).mp4" 2>&1 >/dev/null) ||
  notify-send -u critical "Recording failed" "$error"
