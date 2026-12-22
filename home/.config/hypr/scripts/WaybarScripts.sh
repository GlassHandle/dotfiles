#!/bin/bash

config_file=$HOME/.config/hypr/UserConfigs/01-UserDefaults.conf

if [[ ! -f "$config_file" ]]; then
    echo "Error: Configuration file not found!"
    exit 1
fi

term=kitty
files=thunar
while read -r name equals app rest; do
    [[ $equals == = && $app =~ ^[a-zA-Z0-9_./+-]+$ ]] || continue
    case "$name" in
        '$term') term=$app ;;
        '$files') files=$app ;;
    esac
done < "$config_file"

if [[ "$1" == "--btop" ]]; then
    "$term" --title btop sh -c 'btop'
elif [[ "$1" == "--nvtop" ]]; then
    "$term" --title nvtop sh -c 'nvtop'
elif [[ "$1" == "--nmtui" ]]; then
    "$term" nmtui
elif [[ "$1" == "--term" ]]; then
    "$term" &
elif [[ "$1" == "--files" ]]; then
    "$files" &
else
    echo "Usage: $0 [--btop | --nvtop | --nmtui | --term]"
    echo "--btop       : Open btop in a new term"
    echo "--nvtop      : Open nvtop in a new term"
    echo "--nmtui      : Open nmtui in a new term"
    echo "--term   : Launch a term window"
    echo "--files  : Launch a file manager"
fi
