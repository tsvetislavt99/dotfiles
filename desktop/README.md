# Desktop PC only

**Everything in this folder is only for the desktop PC. Do not install it on the laptop.**

The shared setup is in `config/` and `bin/`. The laptop is the main copy of those. `install.sh`, `setup.sh` and `sync.sh` do not touch this folder.

For people and AI agents:

- Changing something for the desktop PC? Change it here, not in `config/`.
- Do not run `sync.sh` on the desktop PC. It would replace the laptop's settings in `config/` with these.
- `home/` mirrors the home folder and `etc/` mirrors `/etc`. `%HOME%` stands for the home folder path.
- Files that also exist in `config/` are full copies with the desktop's changes. If the shared one changes, update the copy here too.

## The PC (check this if you are not sure which computer you are on)

Ryzen 7 9800X3D, Radeon RX 7600 XT, CachyOS with Mango. Main monitor: ASRock PGO27QFS (OLED, 1440p, 240 Hz). Left monitor: Zowie 1080p, turned vertical. Mouse: Corsair Scimitar Elite Wireless SE.

## What's here

| File | What it does | Tied to this hardware? |
|---|---|---|
| `mango/config.conf` | Monitor layout, vertical tiling and Discord on the left monitor | Yes |
| `mango/scripts/pc-widgets.py`, `left-monitor.sh` | PC usage widgets, started at login with Discord | Yes |
| `etc/udev/rules.d/99-gpu-memory-speed.rules` | Keeps the graphics memory at one speed. Without it the OLED flickers | Yes |
| `bin/mouse-battery` | Shows the Corsair mouse's battery, also used by the widgets | Yes |
| `waybar/config.jsonc` | Shows all desktops, no battery or brightness | Partly |
| `mango/keybinds.conf`, `rules.conf`, `scripts/screenshot.sh` | Alt+Shift+4 opens a screenshot in Satty, Alt+Shift+5 takes a quick one | No |
| `bin/xdg-open`, `open-file`, `md-preview` | Ctrl+click a path in Ghostty: code opens in Zed, Markdown in a preview | No |
| `zed/settings.json`, `mimeapps.list` | Zed with VS Code shortcuts, and as the default for code files | No |
| `swaylock/config` | Uses a wallpaper that is in this repo | No |
| `bin/wow-copy` | Copies text so it can be pasted in WoW (Wine) | No |
| `applications/*.desktop` | Launcher entries. The Battle.net one uses Lutris game number 1 | Partly |

"No" means it could move to the shared `config/` later if the laptop should have it too.

## Restore on the desktop PC

Run `setup.sh` first, then this from the repo folder. Replaced files are kept with a `~` at the end of the name.

```
sudo pacman -S --needed satty zed lutris umu-launcher discord gtk-layer-shell webkit2gtk-4.1 python-gobject python-cairo python-markdown-it-py python-pygments
cp -rb desktop/home/. ~/
(cd desktop/home && grep -rlZ '%HOME%' .) | (cd ~ && xargs -0 sed -i "s|%HOME%|$HOME|g")
sudo cp desktop/etc/udev/rules.d/99-gpu-memory-speed.rules /etc/udev/rules.d/
```

Then restart. WoW, its addons and WowUp are not in this repo.
