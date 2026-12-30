# Mango + Everforest

My [Mango](https://github.com/mangowm/mango) desktop on CachyOS, in Everforest Dark colors.

![Four windows in the grid layout](screenshots/grid.png)

![App launcher on the desktop](screenshots/launcher.png)

## Two computers

- **Laptop:** `config/`, `bin/` and `share/`. This is the main setup.
- **Desktop PC:** [`desktop/`](desktop/README.md) has settings **only for that PC**, such as its monitors, widgets and graphics card fix. Do not install them on the laptop.

## Credit

The look is based on [0xnull314/dotfiles](https://github.com/0xnull314/dotfiles): the bar, colors, animations, Rofi themes, lock screen, notification style and fastfetch logo come from there, adapted for my laptop. That repo has the fonts, GTK theme, icons, cursor and wallpapers, which are not copied here.

## What's in it

| Part | App |
|---|---|
| Window manager | Mango |
| Bar | Waybar |
| Launcher, power menu, wallpaper picker | Rofi |
| Notifications | SwayNC, or Dunst if installed |
| Lock screen | swaylock, or hyprlock if installed |
| Terminal and prompt | Ghostty, fish, Starship |

## Install (Arch / CachyOS)

```
sudo pacman -S mangowm waybar rofi swaync awww swaylock swayidle grim slurp wl-clipboard brightnessctl playerctl xdg-desktop-portal-wlr ghostty starship fastfetch
./install.sh
```

On a fresh CachyOS install, `./setup.sh` does all of this plus the fonts, theme and hardware tweaks. [DESKTOP.md](DESKTOP.md) is the full guide for moving a Windows PC over.

`install.sh` backs up any file it replaces. Check these for your own machine:

- `config/mango/input.conf`: keyboard layouts (US and Bulgarian phonetic)
- `config/waybar/config.jsonc`: the CPU temperature sensor path
- `config/fish/config.fish`: expects the CachyOS fish config

## The two looks

`desktop-look everforest` is Waybar, Rofi and SwayNC, as in the screenshots. `desktop-look caelestia` is the [Mango port](https://github.com/evoziosk/caelestia-shell-mango) of [Caelestia](https://github.com/caelestia-dots/shell), with colors from the wallpaper. The choice is kept after a restart.

A new install starts with Everforest. To add Caelestia, after `setup.sh`:

```
sudo pacman -S --needed quickshell cmake ninja aubio swappy gpu-screen-recorder matugen qt6-shadertools qt6-imageformats ttf-material-symbols-variable ttf-cascadia-code-nerd paru
paru -S --needed app2unit libcava qt6-m3shapes-git ttf-rubik-vf
~/.local/bin/caelestia-build
~/.local/bin/ink-icons
~/.local/bin/desktop-look caelestia
```

- On the laptop the bar is always visible, on the left. Change `bar.persistent` and `bar.onRight` in `config/caelestia/shell.json`.
- The weather finds the location from the internet address, through ip-api.com. Set `services.weatherLocation` in the same file to avoid that.
- Icons are recolors of [YAMIS](https://bitbucket.org/dirn-typo/yet-another-monochrome-icon-set) and [Gruvbox Plus](https://github.com/SylEleuth/gruvbox-plus-icon-pack) (both GPL-3.0), built by `ink-icons`.

## Main shortcuts

| Keys | Action |
|---|---|
| Super+Enter | Terminal |
| Super+Space / Super+D | Apps |
| Super+Q | Close window |
| Super+1-9 | Workspace (add Shift to move a window there) |
| Super+G / Super+S | Grid / scroller layout |
| Super+W | Wallpaper |
| Super+Alt+K | Switch keyboard layout |
| Super+L | Lock |
| Super+Esc | Power menu |
| Alt+Shift+4 / 5 | Screenshot with editor / quick screenshot |
| Alt+Shift+6 | Start or stop a screen recording (needs Caelestia) |
| Super+D, Super+N, Super+/ | In Caelestia: dashboard, notifications, all shortcuts |
| Ctrl+click a path in Ghostty | Code opens in Zed, Markdown in a preview |

## Updating

`./sync.sh` copies the live configs into the repo.
