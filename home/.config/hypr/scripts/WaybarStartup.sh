#!/usr/bin/env bash
if [[ ${1:-} == -r ]]; then shift; set -- --restart "$@"; fi
exec "$HOME/.config/hypr/hyde-lua/waybar.sh" "$@"
