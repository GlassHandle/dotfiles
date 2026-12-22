#!/usr/bin/env bash
#  SPDX-License-Identifier: GPL-3.0-or-later

hypr_runtime_dir() {
  printf '%s\n' "${XDG_RUNTIME_DIR:-/run/user/$(id -u)}/hypr"
}

hypr_instance_signature() {
  local runtime_dir sig_dir

  runtime_dir="$(hypr_runtime_dir)"

  if [ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ] \
    && [ -S "$runtime_dir/$HYPRLAND_INSTANCE_SIGNATURE/.socket.sock" ]; then
    printf '%s\n' "$HYPRLAND_INSTANCE_SIGNATURE"
    return 0
  fi

  for sig_dir in "$runtime_dir"/*/; do
    [ -S "${sig_dir}.socket.sock" ] || continue
    printf '%s\n' "$(basename "$sig_dir")"
    return 0
  done

  return 1
}

hypr_socket_path() {
  local kind="${1:-socket1}" sig

  sig="$(hypr_instance_signature)" || return 1

  case "$kind" in
  socket2)
    printf '%s\n' "$(hypr_runtime_dir)/$sig/.socket2.sock"
    ;;
  *)
    printf '%s\n' "$(hypr_runtime_dir)/$sig/.socket.sock"
    ;;
  esac
}

hypr_request() {
  local socket

  command -v socat >/dev/null 2>&1 || return 1
  socket="$(hypr_socket_path socket1)" || return 1

  printf '%s' "$1" | socat - "UNIX-CONNECT:$socket" 2>/dev/null
}

hypr_emit_event() {
  local name="$1"

  command -v hyprctl >/dev/null 2>&1 || return 1
  hyprctl dispatch "hl.dsp.event(\"$name\")" >/dev/null 2>&1 || true
}
