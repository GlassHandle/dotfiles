hl.on("hyprland.start", function()
    hl.exec_cmd("mkdir -p $XDG_RUNTIME_DIR/hyde $XDG_STATE_HOME/hyde $XDG_CACHE_HOME/hyde/wallbash")
    hl.exec_cmd("dbus-update-activation-environment --systemd WAYLAND_DISPLAY XDG_CURRENT_DESKTOP XDG_SESSION_TYPE XDG_SESSION_DESKTOP XDG_CONFIG_HOME QT_QPA_PLATFORMTHEME HYPRLAND_INSTANCE_SIGNATURE PATH")
    for _,command in ipairs({
        "test ! -d \"$HOME/.local/share/icons/Bibata-Modern-Ice\" || hyprctl setcursor Bibata-Modern-Ice 24",
        "systemctl --user start hyprpolkitagent.service",
        "pgrep -u $UID -x swaync >/dev/null || swaync",
        "$HOME/.config/hypr/hyde-lua/waybar.sh",
        "$HOME/.local/bin/glass-viz start",
        "pgrep -u $UID -x hypridle >/dev/null || hypridle",
        "wl-paste --type text --watch cliphist store",
        "wl-paste --type image --watch cliphist store",
        "nm-applet --indicator", "blueman-applet",
        "command -v udiskie >/dev/null && udiskie --no-automount --smart-tray",
        "batterynotify.sh",
        "$HOME/.config/hypr/hyde-lua/hyde-picker restore",
    }) do hl.exec_cmd(command) end
end)
