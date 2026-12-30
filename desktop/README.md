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
| `bin/desktop-look` | Switches between the Caelestia and Everforest looks | No |
| `mango/look-*.conf`, `autostart.sh`, `caelestia/` | Settings for each look. Caelestia runs on the main monitor only | Partly |
| `bin/caelestia-build`, `caelestia-shell`, `caelestia-colors` | Build and run Caelestia, and copy its wallpaper colors to Mango and Ghostty | Partly |
| `ghostty/config` | The shared one, plus the wallpaper colors | No |
| `mango/config.conf` | Monitor layout, vertical tiling and Discord on the left monitor | Yes |
| `mango/scripts/pc-widgets.py`, `left-monitor.sh` | PC usage widgets, started at login with Discord. Their colors follow the look and, in Caelestia, the wallpaper | Yes |
| `etc/udev/rules.d/99-gpu-memory-speed.rules` | Keeps the graphics memory at one speed. Without it the OLED flickers | Yes |
| `etc/udev/rules.d/70-monsgeek-fun60.rules` | Lets Chromium change the FUN60 keyboard's keys through [sharkfin](https://app.getsharkfin.com/). Fn+WASD as arrows is saved in the keyboard itself | Yes |
| `bin/mouse-battery` | Shows the Corsair mouse's battery, also used by the widgets | Yes |
| `waybar/config.jsonc` | Shows all desktops, no battery or brightness | Partly |
| `mango/keybinds.conf`, `rules.conf`, `scripts/screenshot.sh` | Alt+Shift+4 opens a screenshot in Satty, Alt+Shift+5 takes a quick one | No |
| `bin/xdg-open`, `open-file`, `md-preview` | Ctrl+click a path in Ghostty: code opens in Zed, Markdown in a preview | No |
| `zed/settings.json`, `mimeapps.list` | Zed with VS Code shortcuts, and as the default for code files | No |
| `swaylock/config` | Uses a wallpaper that is in this repo | No |
| `bin/wow-copy` | Copies text so it can be pasted in WoW (Wine) | No |
| `applications/*.desktop` | Launcher entries. The Battle.net one uses Lutris game number 1 | Partly |

"No" means it could move to the shared `config/` later if the laptop should have it too.

## The two looks

`desktop-look caelestia` or `desktop-look everforest`. The choice is kept after a restart.

Caelestia is the look from [this post](https://www.reddit.com/r/unixporn/comments/1l5ll27/hyprland_i_3_quickshell/), using the [Mango port](https://github.com/evoziosk/caelestia-shell-mango) of [Caelestia](https://github.com/caelestia-dots/shell). `caelestia-build` pins the version and adds `local-changes.patch`: Super+W opens the wallpaper picker, the bar can sit on the right, and the lock screen shows only the clock, picture and password on a vertical monitor.

- It needs the official `quickshell` package. `noctalia-qs` does not work.
- The bar hides itself to be easier on the OLED: move the mouse to the right edge. It is on the right because the left edge borders the other monitor. Set `bar.onRight` in `caelestia/shell.json` to change that.
- Idle: locks after 15 minutes and never suspends. The port's own default suspends after 10.
- The weather finds the location from the internet address, through ip-api.com. Set `services.weatherLocation` in `caelestia/shell.json` to avoid that.
- Log: `~/.cache/desktop-look.log`

| Keys | In Caelestia |
|---|---|
| Super+Space | Apps (type `>` for commands such as light or dark) |
| Super+D | Dashboard |
| Super+W | Wallpaper, which also changes the colors |
| Super+N | Notifications |
| Super+L / Super+Esc | Lock / power menu |
| Super+/ | All shortcuts |

## Restore on the desktop PC

Run `setup.sh` first, then this from the repo folder. Replaced files are kept with a `~` at the end of the name.

```
sudo pacman -S --needed satty zed lutris umu-launcher discord gtk-layer-shell webkit2gtk-4.1 python-gobject python-cairo python-markdown-it-py python-pygments
cp -rb desktop/home/. ~/
paru -S --needed quickshell cmake ninja aubio swappy gpu-screen-recorder matugen qt6-shadertools qt6-imageformats ttf-material-symbols-variable ttf-cascadia-code-nerd libcava qt6-m3shapes-git app2unit ttf-rubik-vf
(cd desktop/home && grep -rlZ '%HOME%' .) | (cd ~ && xargs -0 sed -i "s|%HOME%|$HOME|g")
~/.local/bin/caelestia-build
sudo cp desktop/etc/udev/rules.d/*.rules /etc/udev/rules.d/
```

Then restart. WoW, its addons and WowUp are not in this repo.
