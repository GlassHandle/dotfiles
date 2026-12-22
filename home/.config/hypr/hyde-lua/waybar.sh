#!/usr/bin/env bash
set -eu
: "${HYPRLAND_INSTANCE_SIGNATURE:?Run from a terminal inside Hyprland}"
: "${WAYLAND_DISPLAY:?No Wayland display}"
: "${XDG_RUNTIME_DIR:?No session runtime directory}"
export XDG_CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
export XDG_DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
export PATH="$HOME/.local/bin:$HOME/.local/lib/hyde:$PATH"
config="$XDG_CONFIG_HOME/hypr/waybar/config"
style="$XDG_CONFIG_HOME/hypr/waybar/active.css"
[[ -r $config && -r $style ]] || { echo "Missing $config or $style" >&2; exit 1; }
command -v waybar >/dev/null
if [[ ${1:-} == --check ]]; then
    printf 'Config %s\nStyle %s\n' "$config" "$style"
    exit
fi
hyprctl -j monitors >/dev/null || { echo "Cannot contact Hyprland" >&2; exit 1; }
exec 9>"$XDG_RUNTIME_DIR/waybar-jakoolit-$WAYLAND_DISPLAY.lock"
flock -w 5 9
while read -r pid; do
    [[ -r /proc/$pid/environ ]] || continue
    grep -zFxq "WAYLAND_DISPLAY=$WAYLAND_DISPLAY" "/proc/$pid/environ" || continue
    grep -zFxq "HYPRLAND_INSTANCE_SIGNATURE=$HYPRLAND_INSTANCE_SIGNATURE" "/proc/$pid/environ" || continue
    if [[ ${1:-} != --restart ]] && grep -zFxq "$config" "/proc/$pid/cmdline" && grep -zFxq "$style" "/proc/$pid/cmdline"; then
        exit 0
    fi
    kill -TERM "$pid" || continue
    for i in {1..30}; do kill -0 "$pid" 2>/dev/null || break; sleep .1; done
    if kill -0 "$pid" 2>/dev/null; then echo "Waybar $pid is still exiting" >&2; exit 1; fi
done < <(pgrep -u "$UID" -x waybar || true)
log="$XDG_RUNTIME_DIR/waybar-jakoolit.log"
nohup waybar -c "$config" -s "$style" 9>&- </dev/null >"$log" 2>&1 &
pid=$!
sleep 1
if ! kill -0 "$pid" 2>/dev/null; then tail -25 "$log" >&2; exit 1; fi
printf 'Started JaKooLit Waybar (%s). Log %s\n' "$pid" "$log"
