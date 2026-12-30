#!/usr/bin/env bash
# Set up a fresh CachyOS install: packages, fonts and theme, configs, hardware tweaks.
# Run as your normal user. Safe to run again.
set -euo pipefail
repo=$(cd "$(dirname "$0")" && pwd)
if [[ $EUID -eq 0 ]]; then echo "Run this without sudo; it asks when it needs to." >&2; exit 1; fi

echo "==> Packages"
sudo pacman -Syu --needed \
  mangowm waybar rofi swaync awww swaylock swayidle grim slurp wl-clipboard \
  brightnessctl playerctl pavucontrol xdg-desktop-portal-wlr polkit-kde-agent \
  ghostty fish cachyos-fish-config starship fastfetch git jq wlr-randr dolphin \
  satty zed python-markdown-it-py python-pygments python-gobject webkit2gtk-4.1

echo "==> Fonts, theme, icons, cursor and wallpapers from 0xnull314/dotfiles"
# Pinned to the version this setup was checked with
commit=b90dc24c89fc826e49dbc6a9db75d676d2869b81
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git -C "$tmp" init -q
git -C "$tmp" fetch -q --depth 1 https://github.com/0xnull314/dotfiles "$commit"
git -C "$tmp" checkout -q FETCH_HEAD
share="$HOME/.local/share"
mkdir -p "$share/fonts/everforest-rice" "$share/themes" "$share/icons" "$HOME/Pictures/Wallpapers"
for f in JetBrainsMonoNerdFontMono-Medium.ttf JetBrainsMonoNerdFontMono-MediumItalic.ttf Monocraft.otf NotoSansMonoCJKhk-VF.ttf; do
  cp "$tmp/local/share/fonts/$f" "$share/fonts/everforest-rice/"
done
cp -r "$tmp/local/share/themes/Everforest-BL-MB-Dark" "$share/themes/"
cp -r "$tmp/local/share/icons/Bibata-Modern-Classic" "$tmp/local/share/icons/Gruvbox-Plus-Dark" "$share/icons/"
cp -rn "$tmp/home/Pictures/Wallpapers/." "$HOME/Pictures/Wallpapers/"
fc-cache -f

echo "==> Configs"
"$repo/install.sh"

echo "==> Hardware"
bar="$HOME/.config/waybar/config.jsonc"
if ! compgen -G '/sys/class/power_supply/BAT*' >/dev/null; then
  sed -i '/^ *"battery",$/d' "$bar"
  echo "No battery: removed from the bar"
fi
if ! compgen -G '/sys/class/backlight/*' >/dev/null; then
  sed -i '/^ *"backlight",$/d' "$bar"
  echo "No screen backlight: removed from the bar"
fi
sensor=''
for h in /sys/class/hwmon/hwmon*; do
  case $(cat "$h/name") in k10temp|coretemp) sensor=$(dirname "$(readlink -f "$h")"); break ;; esac
done
if [[ -n $sensor ]]; then
  sed -i "s|\"hwmon-path-abs\": \".*\"|\"hwmon-path-abs\": \"$sensor\"|" "$bar"
  echo "CPU temperature sensor: $sensor"
else
  sed -i '/^ *"temperature",$/d' "$bar"
  echo "No CPU temperature sensor found: removed from the bar"
fi

echo "==> Keyboard layouts in Plasma (Mango has its own)"
if command -v kwriteconfig6 >/dev/null; then
  k() { kwriteconfig6 --notify --file kxkbrc --group Layout --key "$1" "$2"; }
  k LayoutList us,bg; k VariantList ,phonetic; k Options ctrl:ralt_rctrl
  k ResetOldOptions true; k Use true
fi

echo "==> Claude Code status line"
s="$HOME/.claude/settings.json"
mkdir -p "$HOME/.claude"
[[ -s $s ]] || echo '{}' >"$s"
jq --arg c "$HOME/.local/bin/claude-statusline" '.statusLine //= {type: "command", command: $c}' "$s" >"$tmp/settings.json"
cat "$tmp/settings.json" >"$s"

echo
echo "All done. Log out and choose Mango on the login screen."
