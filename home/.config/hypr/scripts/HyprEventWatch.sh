#!/usr/bin/env bash
#  SPDX-License-Identifier: GPL-3.0-or-later

set -uo pipefail

SCRIPTSDIR="${XDG_CONFIG_HOME:-$HOME/.config}/hypr/scripts"
. "$SCRIPTSDIR/HyprIPC.sh"

mode="${1:-layout}"
case "$mode" in
layout | keyboard) ;;
*)
  printf 'Usage: %s [layout|keyboard]\n' "$(basename "$0")" >&2
  exit 2
  ;;
esac

KEYBOARD_IGNORE_RE='--\(avrcp\)|Bluetooth Speaker|Other Device'

RUNTIME_DIR="${XDG_RUNTIME_DIR:-/tmp}"
parent_pid="$PPID"
pidfile="$RUNTIME_DIR/hypr-event-watch-$mode.$parent_pid.pid"
fifo="$RUNTIME_DIR/hypr-event-watch-$mode.$parent_pid.fifo"
socat_pid=""

if [ -f "$pidfile" ]; then
  oldpid="$(cat "$pidfile" 2>/dev/null || true)"
  if [ -n "$oldpid" ] && [ "$oldpid" != "$$" ] && kill -0 "$oldpid" 2>/dev/null; then
    kill "$oldpid" 2>/dev/null || true
    sleep 0.1 || true
  fi
fi
printf '%d' $$ >"$pidfile"

cleanup() {
  [ -n "$socat_pid" ] && kill "$socat_pid" 2>/dev/null
  pkill -P "$$" 2>/dev/null || true
  rm -f "$pidfile" "$fifo"
}
trap cleanup EXIT
trap 'exit 143' INT TERM

render_layout() {
  "$SCRIPTSDIR/HyprLayoutModule.sh" status 2>/dev/null || true
}

render_keyboard() {
  local devices short

  devices="$(hypr_request 'j/devices')" || return 0
  [ -n "$devices" ] || return 0

  short="$(jq -r --arg ignore "$KEYBOARD_IGNORE_RE" '
    [ .keyboards[]? | select((.name // "") | test($ignore) | not) ][0]
    | (.layout // "") as $layouts
    | (.variant // "") as $variants
    | (.active_layout_index // 0 | tonumber? // 0) as $index
    | ($layouts | split(",")) as $l
    | ($variants | split(",")) as $v
    | "\($l[$index] // "")\(if ($v[$index] // "") != "" then "(" + $v[$index] + ")" else "" end)"
  ' <<<"$devices" 2>/dev/null)" || return 0
  [ -n "$short" ] || return 0

  printf '%s\n' "$short"
}

render() {
  case "$mode" in
  layout) render_layout ;;
  keyboard) render_keyboard ;;
  esac
  return 0
}

case "$mode" in
layout)
  event_re='^(custom|workspace|workspacev2|focusedmon|monitoradded|monitorremoved|configreloaded)>>'
  ;;
keyboard)
  event_re='^activelayout>>'
  ;;
esac

render

while :; do
  socket="$(hypr_socket_path socket2)" || {
    sleep 1
    continue
  }

  rm -f "$fifo"
  if ! mkfifo "$fifo" 2>/dev/null; then
    sleep 1
    continue
  fi

  socat -U - "UNIX-CONNECT:$socket" >"$fifo" 2>/dev/null &
  socat_pid=$!

  while :; do
    if IFS= read -r -t 5 line; then
      [[ "$line" =~ $event_re ]] || continue
      render
      continue
    fi

    kill -0 "$parent_pid" 2>/dev/null || exit 0

    kill -0 "$socat_pid" 2>/dev/null || break
  done <"$fifo"

  kill "$socat_pid" 2>/dev/null || true
  wait "$socat_pid" 2>/dev/null || true
  socat_pid=""
  rm -f "$fifo"

  sleep 1
done
