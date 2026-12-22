#!/usr/bin/env bash
set -eu
layout=${1:-}
if [[ -z $layout ]]; then
    layout=master
    if [[ $(hyprctl -j activeworkspace | jq -r .tiledLayout) == master ]]; then layout=dwindle; fi
fi
case "$layout" in master|dwindle|scrolling|monocle) ;; *) exit 2 ;; esac
hyprctl eval "
local w = hl.get_active_workspace()
if w and not w.special then
    glass_layouts = glass_layouts or {}
    local rules = glass_layouts[w.id] or {}
    glass_layouts[w.id] = rules
    for _, rule in pairs(rules) do rule:set_enabled(false) end
    if rules['$layout'] then
        rules['$layout']:set_enabled(true)
    else
        rules['$layout'] = hl.workspace_rule({workspace=tostring(w.id), layout='$layout'})
    end
end"
