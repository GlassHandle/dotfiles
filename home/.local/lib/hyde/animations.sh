#!/usr/bin/env bash
set -eu
case ${1:---select} in
    -h|--help) echo "Usage: animations.sh [--select]"; exit 0 ;;
    -S|--select) ;;
    *) exit 2 ;;
esac

conf="${XDG_CONFIG_HOME:-$HOME/.config}/hypr"
mapfile -t presets < <(sed -n 's/^presets\["\([^"]*\)"\]=function().*/\1/p' "$conf/hyde-lua/animations.lua")
(( ${#presets[@]} )) || exit 1
current=$(sed -n 's/^\$ANIMATION=//p' "$conf/animations.conf")
selected=0
labels=()
for index in "${!presets[@]}"; do
    name=${presets[index]}
    if [[ $name == "$current" ]]; then selected=$index; fi
    case "$name" in
        disable) labels+=("Disable Animation") ;;
        theme) labels+=("Theme Preference") ;;
        *) labels+=("$name") ;;
    esac
done

choice=$(printf '%s\n' "${labels[@]}" |
    rofi -dmenu -i -no-custom -format i -selected-row "$selected" -p "Select animation" \
         -theme "${ROFI_ANIMATION_STYLE:-clipboard}" \
         -theme-str "* {font: \"${ROFI_ANIMATION_FONT:-${ROFI_FONT:-JetBrainsMono Nerd Font}} ${ROFI_ANIMATION_SCALE:-${ROFI_SCALE:-10}}\";}") || exit 0
[[ $choice =~ ^[0-9]+$ ]] && ((choice < ${#presets[@]})) || exit 1
name=${presets[choice]}
if [[ $current != "$name" ]]; then
    temp=$(mktemp "$conf/.animation.XXXXXX")
    trap 'rm -f -- "$temp"' EXIT
    printf '$ANIMATION=%s\n' "$name" >"$temp"
    mv -fT -- "$temp" "$conf/animations.conf"
fi
notify-send -i preferences-desktop-display "Animation" "${labels[choice]}"
