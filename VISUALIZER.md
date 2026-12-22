# Glass Hypr audio visualizer

On an existing Hyprland desktop, run `~/.local/bin/glass-viz activate` once to reload Hyprland, restart JaKooLit Waybar and start the shared audio reader. On a fresh login startup is automatic. Use `glass-viz start` to start just the engine. The executable lives in `~/.local/bin`.

## Controls

| Action | Shortcut | Command |
| --- | --- | --- |
| Expand or retract | Super + Alt + V | `glass-viz toggle` |
| Select a mode | Super + Ctrl + V | `glass-viz menu` |
| Next mode | Super + Ctrl + Shift + V | `glass-viz next` |

Change the three `glass-viz` bindings in `~/.config/hypr/hyde-lua/bindings.lua` to remap them, then run `hyprctl reload`. Super + V and Super + Shift + V remain clipboard shortcuts.

Wave is the default mode. The engine reads Waybar layer positions from Hyprland. A horizontal bar sends the visualizer down from the top or up from the bottom. A vertical bar sends it right from the left edge or left from the right edge. Each bar gets a surface tracking its actual length and margins, including multi-bar layouts. Layout changes settle in about a second. No Waybar surface means no spectrum on that output.

The GTK layer-shell surface uses the bottom layer above a background wallpaper. It ignores exclusive zones, requests no keyboard focus, has an empty pointer region and reserves no space. Your existing window opacity, blur and gaps determine how much shows through. An opaque window covers the effect.

## Modes

Choose with `glass-viz mode spectrum`, replacing the last word with any name below. These previews were rendered by the same shaders using test band levels.

| Preview | Mode | What changes |
| --- | --- | --- |
| ![](home/.config/hypr/visualizer/previews/spectrum.png) | spectrum | Rounded frequency bars with bright tips |
| ![](home/.config/hypr/visualizer/previews/wave.png) | wave | Smooth cubic interpolation across frequency bands |
| ![](home/.config/hypr/visualizer/previews/mirrored.png) | mirrored | Bass in the center with symmetrical higher bands |
| ![](home/.config/hypr/visualizer/previews/particles.png) | particles | Falling points driven by band energy at their launch time |
| ![](home/.config/hypr/visualizer/previews/aurora.png) | aurora | Three translucent ribbons driven by low, middle and high bands |
| ![](home/.config/hypr/visualizer/previews/rain.png) | rain | Digital trails whose brightness and velocity follow energy |
| ![](home/.config/hypr/visualizer/previews/pulse.png) | pulse | Expanding rings triggered by bass onsets |
| ![](home/.config/hypr/visualizer/previews/digital.png) | digital | Segmented LED bars |
| ![](home/.config/hypr/visualizer/previews/waterfall.png) | waterfall | Frequency history moving away from the bar |
| ![](home/.config/hypr/visualizer/previews/ambient.png) | ambient | Drifting pools of light along Waybar glow faintly in silence and spread with bass and volume |

## Tune the effect

```sh
glass-viz show
glass-viz hide
glass-viz mode aurora
glass-viz set height 180 opacity 0.96 bars 112 spacing 3
glass-viz set sensitivity 1.25 attack 32 decay 280 smoothing 0.24 bass 1.15
glass-viz set gravity 1 particle_decay 1.35 fps 60 transition 420
glass-viz colors '#89dceb' '#b4befe' '#cba6f7'
glass-viz colors auto
glass-viz reset
```

Each numeric option also works individually, for example `glass-viz height 150`. Height is the inward depth for every edge. Sizes are in logical pixels. Attack, decay and crossfade transition use milliseconds. Sensitivity and bass are gain multipliers. Higher particle decay shortens the trail.

| Setting | Accepted range |
| --- | --- |
| height, bars, spacing | 20–2160, 4–256, 0–60 |
| opacity, smoothing | 0–1 |
| sensitivity, bass | 0.05–8, 0–5 |
| attack, decay, transition | 1–1500, 10–5000, 60–2000 |
| gravity, particle_decay | 0.1–6, 0.1–8 |
| fps | 10–120, targeting 60 by default |

Opacity defaults to 96%. For a softer effect, run `glass-viz opacity 0.72`. Auto brightens and saturates the JaKooLit Wallust colors for the visualizer alone. Manual hex colors bypass that adjustment. One color gives a solid fill and two or three create a gradient.

When a wallpaper is newer, the engine reads the awww output cache and HyDE wallpaper link, then uses the installed Wallust settings to extract colors in a private runtime folder. No terminal sequences or other theme templates run. Without Wallust, the saved CSS palette remains available. Wallust is an optional separate installation.

Use `hyprctl monitors` to find an output name. Per-monitor choices override just the specified fields of the default profile. Global controls change the defaults. Reset an output to resume inheriting all defaults.

```sh
glass-viz -m eDP-1 mode waterfall
glass-viz -m eDP-1 set height 130 opacity 0.6
glass-viz -m DP-1 hide
glass-viz -m eDP-1 status
glass-viz -m eDP-1 reset
```

Settings persist in `~/.local/state/glass-hypr/visualizer.json`. Only preference changes write this file.

## Runtime and tests

The engine needs a Hyprland Wayland session, GTK 3 with GTK layer-shell, PyGObject, Pycairo, an OpenGL 3.3 driver, PipeWire and CAVA. It uses a private CAVA config with automatic PipeWire output selection, 128 mono frequency bins, 8-bit binary frames and 60 Hz capture. Wave is a frequency contour. No mode needs phase or time-domain PCM. One shared-memory reader supplies the existing JaKooLit meter. Hiding the desktop finishes the retraction and suspends frame scheduling while the audio reader continues.

Use `glass-viz status` to check the process IDs, output rectangles and settings. Play audio while testing. The meter remains active even if you hide the background visualization. Check the runtime log and Hyprland layer list if nothing appears.

```sh
tail -40 "$XDG_RUNTIME_DIR/glass-viz-$WAYLAND_DISPLAY/engine.log"
hyprctl -j layers
wpctl status
```

Run checks from the repo root. The audio test feeds two local test tones to CAVA using a private FIFO. The GPU test uses a surfaceless Mesa context and requires Mesa's software driver. These checks do not interact with the current output device or verify live Wayland composition.

```sh
python3 -B tests/visualizer.py
python3 -B tests/visualizer_audio.py
python3 -B tests/visualizer_gpu.py
```
