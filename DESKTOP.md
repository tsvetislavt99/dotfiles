# Windows PC to CachyOS + Mango

Fresh start: the Windows drive is wiped completely, no dual boot.

## 1. Before you wipe Windows

- [ ] Copy what you want to keep to an external drive or the cloud: Documents, Desktop, Downloads, Pictures, game saves without cloud sync, SSH keys, `.env` files, projects that are not pushed
- [ ] Browser: turn on sync, or export bookmarks and passwords
- [ ] Two-factor codes and password manager: check you can open them **without this PC**
- [ ] Games: look up your multiplayer ones on [areweanticheatyet.com](https://areweanticheatyet.com). Some anti-cheats block Linux
- [ ] If other drives stay in the PC and use BitLocker, turn it off on them and wait until it finishes
- [ ] Open one or two files from the backup to check that it works

## 2. USB stick (8 GB or more, it gets erased)

1. Download the **Desktop** ISO from [cachyos.org/download](https://cachyos.org/download/).
2. Write it with [Rufus](https://rufus.ie) or [balenaEtcher](https://etcher.balena.io).

## 3. BIOS

Restart and press Del or F2 (it depends on the board).

- **Secure Boot:** off
- **CSM / Legacy boot:** off

Save, then pick the USB stick in the boot menu (often F8, F11 or F12).

## 4. Install

If the PC has several drives, unplug the ones you want to keep, or check the size and model carefully in the partition step.

| Step | Choose |
|---|---|
| Bootloader | **Limine** (same as the laptop, can boot older snapshots) |
| Partitions | **Erase disk**, on the Windows drive |
| File system | **btrfs** |
| Desktop | **KDE Plasma** (Mango is added next to it, and Plasma is the fallback) |

**Erase disk cannot be undone.** Afterwards, restart and remove the stick.

## 5. Get this setup

Log in to Plasma, connect to the internet, open Konsole:

```
sudo pacman -Syu --needed git
git clone https://github.com/tsvetislavt99/dotfiles ~/Projects/mango-dotfiles
~/Projects/mango-dotfiles/setup.sh
```

It installs the packages, fonts, theme, wallpapers, configs and the Bulgarian phonetic keyboard. It also takes the battery and brightness out of the bar if the PC has none, and finds the CPU temperature sensor. Files it replaces are backed up.

**Restart**, then choose **Mango** on the login screen.

## 6. Monitors

If the refresh rate or the order of the monitors is wrong, run `wlr-randr` in Mango to see their names and modes. Then add a line for each to the end of `~/.config/mango/config.conf`:

```
monitor_rule=name:^DP-1$,width:2560,height:1440,refresh:144,x:0,y:0
monitor_rule=name:^HDMI-A-1$,width:1920,height:1080,refresh:60,x:2560,y:0
```

`x` is where the monitor starts, so the second one begins where the first ends. Reload with Super+Shift+R.

## 7. Apps

```
sudo pacman -S --needed firefox discord steam spotify-launcher github-cli protonup-qt
curl -fsSL https://claude.ai/install.sh | bash
gh auth login
```

## 8. This PC's own settings

[`desktop/`](desktop/README.md) has the monitors, widgets, OLED flicker fix and app settings made for this PC, and how to restore them.

## If something goes wrong

- **Black screen in Mango:** press Ctrl+Alt+F3, log in, run `sudo reboot`, and choose Plasma on the login screen
- **Graphics driver missing:** `sudo chwd -a`, then restart
- **An update broke something:** pick an older snapshot in the Limine menu at startup

## Later

Run `sync.sh` only on the laptop. On the PC it would put the PC's bar and monitor settings into the repo.
