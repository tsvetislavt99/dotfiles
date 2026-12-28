#!/usr/bin/env bash
if pgrep -x dunst >/dev/null; then dunstctl history-pop; else swaync-client -t -sw; fi
