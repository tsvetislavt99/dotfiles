# Mango + Everforest

My [Mango](https://github.com/mangowm/mango) desktop on CachyOS, in Everforest Dark colors.

![Four windows in the grid layout](screenshots/grid.png)

![App launcher on the desktop](screenshots/launcher.png)

## Two computers

- **Laptop:** `config/` and `bin/`. This is the main setup.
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

## Updating

`./sync.sh` copies the live configs into the repo.
