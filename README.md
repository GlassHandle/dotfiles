An Arch Linux desktop for Hyprland Lua, tested with Hyprland 0.57.2. The desktop uses a 3 px cyan to lilac Prism focus border, 12 px corners, soft shadows and a compact JaKooLit Waybar. Layout, style and color are separate choices.

## Installation

Use a regular account dedicated to Hyprland. This setup expects the standard home directories, Bash, Python 3 and a working Arch graphics stack. Run these commands from the checkout. Review the preview before applying changes, preferably from a TTY while signed out of Hyprland.

```sh
./install.sh --dry-run
./install.sh
```

On a fresh, up-to-date Arch installation, review `packages.txt` first. To include the listed official packages, use the following commands instead.

```sh
./install.sh --dry-run --packages
./install.sh --packages
```

Only pacman runs through sudo. The installer does not configure boot, drivers, login managers, services or other accounts. NetworkManager, Bluetooth, the audio session and screen sharing need working system services. Start a fresh Hyprland session after installing. Check for any existing legacy launch commands that explicitly select a different config or start another bar.

The installer copies individual files and relative links from `home/`. Existing files with matching paths get backed up before replacement. It preserves an existing `~/.local/bin/hyde-shell` and refuses to install through symlinked directories. Unrelated files remain in place. Rerunning after customizing resets changed files to the repo defaults, including bar choices. Preview first.

## Restore an installation

Each install that changes files prints a rollback command. Use the folder name from the first command in place of BACKUP_ID. Undo consecutive installations in reverse order.

```sh
ls ~/.local/state/glass-hypr/backups
./install.sh --dry-run --restore BACKUP_ID
./install.sh --restore BACKUP_ID
```

Restore keeps later edits and reports skipped files with a nonzero exit status. It leaves installed packages, empty directories and backup records in place. Backups are local. Keep a separate copy of important data.

## Controls

| Shortcut | Action |
| --- | --- |
| Super + / | Search shortcuts |
| Super + T | Kitty |
| Super + E | File manager |
| Super + B | Browser |
| Super + Alt + V | Expand or retract the visualizer |
| Super + Ctrl + V | Pick a visualizer mode with previews |
| Super + Ctrl + Shift + V | Cycle visualization modes |
| Super + Ctrl + B | Open border and tile spacing settings |
| Super + Ctrl + Shift + B | Cycle border motion |
| Super + Alt + B | Select a JaKooLit style |
| Super + Shift + B | Choose a bar palette or restore Style defaults |
| Super + Alt + Up / Down | Next or previous bar layout |
| Super + Shift + W | Choose wallpaper |
| Super + Shift + T | Choose desktop palette |

The starting layout is TOP-Default with Colored-Translucent and Style defaults. Graphite Mono supplies the desktop palette. Wave starts visible, with automatic wallpaper colors. Windows use 90% active and 75% inactive opacity by default, with blur off. Application-specific rules live in `rules.lua`. A manual palette takes precedence over the colors supplied by a style. Choose **Style defaults** to see the original colors. Some styles suit horizontal bars better than vertical ones.

The 12 desktop palettes update Rofi and Hyprlock. Matching local GTK themes can also be used. The repo excludes personal wallpapers, full GTK theme packs, browser profiles and shell history. The portable monitor rule uses preferred mode and automatic scaling. Hardware-specific NVIDIA settings are omitted.

## Wallpapers

Press **Super + Shift + W** to choose a wallpaper. Add your own images anywhere under `~/Pictures/wallpapers/` and reopen the picker. It also scans installed HyDE theme folders and falls back to Hyprland's system images.

The installer copies the [Glass Hypr originals](home/Pictures/wallpapers/Glass-Hypr/) and [eight anime wallpapers](home/Pictures/wallpapers/Anime/) into the corresponding `Glass-Hypr/` and `Anime/` folders under `~/Pictures/wallpapers/`. It skips existing filenames and symlinked directories. Click a preview to open the full image.

| Glacial Tide | Ember Ridge | Moonlit Inlet |
| --- | --- | --- |
| [![Cyan and lilac glass ribbon](home/Pictures/wallpapers/Glass-Hypr/glacial-tide.png)](home/Pictures/wallpapers/Glass-Hypr/glacial-tide.png) | [![Sunset over mountain ridges](home/Pictures/wallpapers/Glass-Hypr/ember-ridge.png)](home/Pictures/wallpapers/Glass-Hypr/ember-ridge.png) | [![Moonlit lake and cabin](home/Pictures/wallpapers/Glass-Hypr/moonlit-inlet.png)](home/Pictures/wallpapers/Glass-Hypr/moonlit-inlet.png) |

### Anime

| Rimuru and Milim | The Quintessential Quintuplets | Steins;Gate | Death Note |
| --- | --- | --- | --- |
| [![Rimuru and Milim](home/Pictures/wallpapers/Anime/Rimuru-and-Milim-Starfall.png)](home/Pictures/wallpapers/Anime/Rimuru-and-Milim-Starfall.png) | [![The Quintessential Quintuplets](home/Pictures/wallpapers/Anime/Quintuplets-Last-Train.png)](home/Pictures/wallpapers/Anime/Quintuplets-Last-Train.png) | [![Steins;Gate](home/Pictures/wallpapers/Anime/Steins-Gate-Worldline.png)](home/Pictures/wallpapers/Anime/Steins-Gate-Worldline.png) | [![Death Note](home/Pictures/wallpapers/Anime/Death-Note-The-Gambit.png)](home/Pictures/wallpapers/Anime/Death-Note-The-Gambit.png) |

| Frieren | Jujutsu Kaisen | Cowboy Bebop | Your Name |
| --- | --- | --- | --- |
| [![Frieren](home/Pictures/wallpapers/Anime/Frieren-Blue-Moon.png)](home/Pictures/wallpapers/Anime/Frieren-Blue-Moon.png) | [![Jujutsu Kaisen](home/Pictures/wallpapers/Anime/Jujutsu-Kaisen-Infinity.png)](home/Pictures/wallpapers/Anime/Jujutsu-Kaisen-Infinity.png) | [![Cowboy Bebop](home/Pictures/wallpapers/Anime/Cowboy-Bebop-Red-Eye.png)](home/Pictures/wallpapers/Anime/Cowboy-Bebop-Red-Eye.png) | [![Your Name](home/Pictures/wallpapers/Anime/Your-Name-After-the-Rain.png)](home/Pictures/wallpapers/Anime/Your-Name-After-the-Rain.png) |

## Desktop audio visualizer

The [visualizer guide](VISUALIZER.md) covers the ten effects, automatic orientation, per-monitor settings and tuning. For a running session that still uses the previous Waybar CAVA script, run `~/.local/bin/glass-viz activate` once in a Hyprland terminal. Subsequent logins start it automatically. The desktop and the small JaKooLit meter share one CAVA process.

## Borders and spacing

The default is Prism at normal speed, 3 px wide with the Glass palette. Open **Super + Ctrl + B** and choose Motion. Orbit, Corner loader, Twin lights, Vibrate, Comet and Prism animate the angle of a gradient. Corner loader sweeps a highlight around the window. Vibrate reverses the gradient briefly without moving the window. Color cycle and Breathe fade between colors or opacity levels. Still and Solid stop continuous motion. For battery use, prefer Still or Solid since [looped gradients keep the compositor rendering](https://wiki.hypr.land/configuring/core/animations/).

Choose **Active colors** for nine presets or enter one or three hex colors, for example `#89dceb #b4befe #cba6f7`. The inactive color has a separate picker. Tile spacing sets the gap between tiled windows and the outer margin together. The default is 10 px, with 6, 14 and 18 px alternatives. Speed and border width also have independent controls. Settings are saved in `~/.local/state/glass-hypr/borders`. Game mode suspends border motion and overrides gaps until a reload. Globally disabling animations also disables border motion.

From an installed Hyprland session, the following commands show your settings, select the corner highlight or restore defaults.

```sh
~/.config/hypr/scripts/Borders.py show
~/.config/hypr/scripts/Borders.py corner
~/.config/hypr/scripts/Borders.py reset
```

## Configuration

- `~/.config/zsh/prompt.zsh` supplies the one-line Zsh prompt with a shortened directory, Git branch and status arrow. HyDE loads this hook automatically. For plain Zsh, add `source "$HOME/.config/zsh/prompt.zsh"` at the end of your active .zshrc. The prompt uses Nerd Font icons and leaves the startup banner alone.
- `~/.config/hypr/hyprland.lua` loads the modules under `hyde-lua/`. Use `appearance.lua` for rounding, opacity and monitors. The `borders.lua` module applies the selected borders and gaps after loading the general animation preset.
- `~/.config/hypr/waybar/active.css` controls compact sizing and accents. The selectors manage `config`, `style.css` and `manual.css`. The default Waybar directory points to the same JaKooLit configuration.
- HyDE helpers support existing shortcuts and lock screen layouts. The bundled hyde-shell implements only the commands needed by these files.
- Hyprlock, Hypridle, Rofi, Kitty, SwayNC and wlogout retain their own configuration formats. Niri and Dank Material Shell are outside this profile. Use a separate account for them since apps like Kitty have per-user settings.

Some actions require additional software. Examples include wlogout for the power menu, hyprdvd for the idle animation, udiskie for removable media and nvtop for GPU stats. Review third-party packages separately. The weather module uses waybar-weather when available and includes a Python and shell fallback. Weather lookups can contact external IP location and forecast services. Remove weather modules from your layout to disable them.

## Verify

Run the smoke test with Hyprland, Python GObject and GTK 3 installed. It uses a temporary home, checks Lua parsing and GTK styles, and exercises installation and rollback. It does not start a graphical session.

```sh
python3 -B tests/smoke.py
python3 -B tests/borders.py
# Optional timer simulation with a standalone Lua interpreter
lua tests/border-timers.lua
```

To refresh a running desktop from a terminal inside Hyprland, use

```sh
hyprctl reload
~/.config/hypr/scripts/WaybarStartup.sh --restart
```

Check `$XDG_RUNTIME_DIR/waybar-jakoolit.log` if the bar fails to appear.

See [third-party credits](NOTICE.md) before redistributing.
