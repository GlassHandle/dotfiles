#!/usr/bin/env bash
set -eu
hyprctl eval '
local blur, label
if not hl.get_config("decoration.blur.enabled") then
    blur, label = {enabled=true, size=4, passes=2, ignore_opacity=false}, "Normal blur"
elseif hl.get_config("decoration.blur.passes") == 2 then
    blur, label = {enabled=true, size=2, passes=1, ignore_opacity=false}, "Less blur"
else
    blur, label = {enabled=false, size=6, passes=3, ignore_opacity=true}, "Blur off"
end
hl.config({decoration={blur=blur}})
hl.exec_cmd("notify-send -e -u low \"" .. label .. "\"")
'
