local d,w = hl.dsp,hl.dsp.window
local function move(direction,x,y)
    return function()
        local win = hl.get_active_window()
        if win then
            hl.dispatch(w.move(win.floating and {relative=true,x=x,y=y} or {direction=direction}))
        end
    end
end
local function close()
    local win = hl.get_active_window()
    if not win then return end
    if win.class:lower()=="steam" then
        hl.exec_cmd("command -v xdotool && xdotool windowunmap $(xdotool getactivewindow)")
    else hl.dispatch(w.close()) end
end
local function pin()
    local win = hl.get_active_window()
    if not win then return end
    local pinned = win.pinned
    if not win.floating then hl.dispatch(w.float({action="toggle"})) end
    hl.dispatch(w.pin())
    if pinned then hl.dispatch(w.float({action="toggle"})) end
end
local gaming = false
local function game()
    if gaming then hl.exec_cmd("hyprctl reload"); return end
    gaming=true
    glass_borders.pause()
    hl.config({animations={enabled=false}, general={gaps_in=0,gaps_out=0,border_size=1},
        decoration={rounding=0,active_opacity=1,inactive_opacity=1,fullscreen_opacity=1,
            shadow={enabled=false},blur={enabled=false,xray=true}}})
    hl.window_rule({match={class=".*"},opaque=true})
    for _,ns in ipairs({"waybar","swaync-notification-window","awww-daemon","rofi"}) do
        hl.layer_rule({match={namespace=ns},no_anim=true})
    end
end
hl.window_rule({match={class="^console-dropdown$"},float=true,
    size="(monitor_w*0.75) (monitor_h*0.60)",move="(monitor_w*0.125) 0",
    animation="slide top",workspace="special:console"})
local function console()
    for _,win in ipairs(hl.get_windows()) do
        if win.class=="console-dropdown" then
            hl.dispatch(d.workspace.toggle_special("console"))
            return
        end
    end
    hl.exec_cmd("kitty --class console-dropdown")
end
local shortcuts = {}
local function bind(keys, action, options)
    shortcuts[#shortcuts+1] = action
    hl.bind(keys, action, options)
end
local hints = d.exec_cmd([=[choice=$(sed -n 's/^bind("\([^"]*\)".*description="\([^"]*\)".*/\1    \2/p' "$HOME/.config/hypr/hyde-lua/bindings.lua" | rofi -dmenu -i -no-custom -format i -p Shortcuts) || exit
case "$choice" in ''|*[!0-9]*) exit;; esac
hyprctl eval "hyde_actions.run($((choice+1)))"]=])
hyde_actions = {run=function(i)
    local action=shortcuts[i]
    if type(action)=="function" then action() elseif action then hl.dispatch(action) end
end, game=game, hints=function() hl.dispatch(hints) end, pin=pin, close=close}
bind("SUPER+Q", close, {description="[Window Management] close focused window"})
bind("ALT+F4", close, {description="[Window Management] close focused window"})
bind("SUPER+Delete", d.exec_cmd("hyde-shell logout"), {description="[Window Management] kill hyprland session"})
bind("SUPER+W", w.float({action="toggle"}), {description="[Window Management] Toggle floating"})
bind("SUPER+G", d.group.toggle(), {description="[Window Management] toggle group"})
bind("SHIFT+F11", w.fullscreen(), {description="[Window Management] toggle fullscreen"})
bind("SUPER+L", d.exec_cmd("pidof hyprlock >/dev/null || hyprlock"), {description="[Window Management] lock screen"})
bind("SUPER+SHIFT+F", pin, {description="[Window Management] toggle pin on focused window"})
bind("CTRL+ALT+Delete", d.exec_cmd("$HOME/.local/lib/hyde/logoutlaunch.sh"), {description="[Window Management] logout menu"})
bind("Alt_R+Control_R", d.exec_cmd("pkill -USR1 -u \"$USER\" -x waybar"), {description="[Window Management] toggle waybar and reload config"})
bind("SUPER+CTRL+H", d.group.prev(), {description="[Window Management|Group Navigation] change active group backwards"})
bind("SUPER+CTRL+L", d.group.next(), {description="[Window Management|Group Navigation] change active group forwards"})
bind("SUPER+Left", d.focus({direction="left"}), {description="[Window Management|Change focus] focus left"})
bind("SUPER+Right", d.focus({direction="right"}), {description="[Window Management|Change focus] focus right"})
bind("SUPER+Up", d.focus({direction="up"}), {description="[Window Management|Change focus] focus up"})
bind("SUPER+Down", d.focus({direction="down"}), {description="[Window Management|Change focus] focus down"})
bind("ALT+Tab", w.cycle_next(), {description="[Window Management|Change focus] Cycle focus"})
bind("SUPER+SHIFT+Right", w.resize({relative=true,x=30,y=0}), {description="[Window Management|Resize Active Window] resize window right", repeating=true})
bind("SUPER+SHIFT+Left", w.resize({relative=true,x=-30,y=0}), {description="[Window Management|Resize Active Window] resize window left", repeating=true})
bind("SUPER+SHIFT+Up", w.resize({relative=true,x=0,y=-30}), {description="[Window Management|Resize Active Window] resize window up", repeating=true})
bind("SUPER+SHIFT+Down", w.resize({relative=true,x=0,y=30}), {description="[Window Management|Resize Active Window] resize  window down", repeating=true})
bind("SUPER+SHIFT+CTRL+left", move("left", -30, 0), {description="Move active window to the left", repeating=true})
bind("SUPER+SHIFT+CTRL+right", move("right", 30, 0), {description="Move active window to the right", repeating=true})
bind("SUPER+SHIFT+CTRL+up", move("up", 0, -30), {description="Move active window up", repeating=true})
bind("SUPER+SHIFT+CTRL+down", move("down", 0, 30), {description="Move active window down", repeating=true})
bind("SUPER+mouse:272", w.drag(), {description="[Window Management|Move & Resize with mouse] hold to move window", mouse=true})
bind("SUPER+mouse:273", w.resize(), {description="[Window Management|Move & Resize with mouse] hold to resize window", mouse=true})
bind("SUPER+Z", w.drag(), {description="[Window Management|Move & Resize with mouse] hold to move window", mouse=true})
bind("SUPER+X", w.resize(), {description="[Window Management|Move & Resize with mouse] hold to resize window", mouse=true})
bind("SUPER+J", w.pseudo(), {description="[Window Management] pseudo"})
bind("SUPER+T", d.exec_cmd("kitty"), {description="[Launcher|Apps] terminal emulator"})
bind("SUPER+ALT+T", console, {description="[Launcher|Apps] dropdown terminal"})
bind("SUPER+E", d.exec_cmd("if command -v dolphin; then dolphin; else thunar; fi"), {description="[Launcher|Apps] file explorer"})
bind("SUPER+C", d.exec_cmd("code"), {description="[Launcher|Apps] text editor"})
bind("SUPER+B", d.exec_cmd("if command -v brave; then brave; elif command -v brave-browser; then brave-browser; else firefox; fi"), {description="[Launcher|Apps] web browser"})
bind("CTRL+SHIFT+Escape", d.exec_cmd("$HOME/.local/lib/hyde/sysmonlaunch.sh"), {description="[Launcher|Apps] system monitor"})
bind("SUPER+A", d.exec_cmd("pkill -u $USER -x rofi || $HOME/.local/lib/hyde/rofilaunch.sh d"), {description="[Launcher|Rofi menus] application finder"})
bind("SUPER+TAB", d.exec_cmd("pkill -u $USER -x rofi || $HOME/.local/lib/hyde/rofilaunch.sh w"), {description="[Launcher|Rofi menus] window switcher"})
bind("SUPER+SHIFT+E", d.exec_cmd("pkill -u $USER -x rofi || $HOME/.local/lib/hyde/rofilaunch.sh f"), {description="[Launcher|Rofi menus] file finder"})
bind("SUPER+slash", hints, {description="[Launcher|Rofi menus] keybindings hint"})
bind("SUPER+comma", d.exec_cmd("pkill -u $USER -x rofi || $HOME/.local/lib/hyde/emoji-picker.sh"), {description="[Launcher|Rofi menus] emoji  picker"})
bind("SUPER+period", d.exec_cmd("pkill -u $USER -x rofi || $HOME/.local/lib/hyde/glyph-picker.sh"), {description="[Launcher|Rofi menus] glyph picker"})
bind("SUPER+V", d.exec_cmd("pkill -u $USER -x rofi || $HOME/.local/lib/hyde/cliphist.sh -c"), {description="[Launcher|Rofi menus] clipboard"})
bind("SUPER+SHIFT+V", d.exec_cmd("pkill -u $USER -x rofi || $HOME/.local/lib/hyde/cliphist.sh"), {description="[Launcher|Rofi menus] clipboard manager"})
bind("SUPER+SHIFT+A", d.exec_cmd("pkill -u $USER -x rofi || $HOME/.local/lib/hyde/rofiselect.sh"), {description="[Launcher|Rofi menus] select rofi launcher"})
bind("F10", d.exec_cmd("$HOME/.local/lib/hyde/volumecontrol.sh -o m"), {description="[Hardware Controls|Audio] toggle mute output", locked=true})
bind("XF86AudioMute", d.exec_cmd("$HOME/.local/lib/hyde/volumecontrol.sh -o m"), {description="[Hardware Controls|Audio]  toggle mute output", locked=true})
bind("F11", d.exec_cmd("$HOME/.local/lib/hyde/volumecontrol.sh -o d"), {description="[Hardware Controls|Audio] decrease volume", repeating=true, locked=true})
bind("F12", d.exec_cmd("$HOME/.local/lib/hyde/volumecontrol.sh -o i"), {description="[Hardware Controls|Audio] increase volume", repeating=true, locked=true})
bind("XF86AudioMicMute", d.exec_cmd("$HOME/.local/lib/hyde/volumecontrol.sh -i m"), {description="[Hardware Controls|Audio] un/mute microphone", locked=true})
bind("XF86AudioLowerVolume", d.exec_cmd("$HOME/.local/lib/hyde/volumecontrol.sh -o d"), {description="[Hardware Controls|Audio] decrease volume", repeating=true, locked=true})
bind("XF86AudioRaiseVolume", d.exec_cmd("$HOME/.local/lib/hyde/volumecontrol.sh -o i"), {description="[Hardware Controls|Audio] increase volume", repeating=true, locked=true})
bind("XF86AudioPlay", d.exec_cmd("playerctl play-pause"), {description="[Hardware Controls|Media] play media", locked=true})
bind("XF86AudioPause", d.exec_cmd("playerctl play-pause"), {description="[Hardware Controls|Media] pause media", locked=true})
bind("XF86AudioNext", d.exec_cmd("playerctl next"), {description="[Hardware Controls|Media] next media", locked=true})
bind("XF86AudioPrev", d.exec_cmd("playerctl previous"), {description="[Hardware Controls|Media]  previous media", locked=true})
bind("XF86MonBrightnessUp", d.exec_cmd("$HOME/.local/lib/hyde/brightnesscontrol.sh i"), {description="[Hardware Controls|Brightness] increase brightness", repeating=true, locked=true})
bind("XF86MonBrightnessDown", d.exec_cmd("$HOME/.local/lib/hyde/brightnesscontrol.sh d"), {description="[Hardware Controls|Brightness] decrease brightness", repeating=true, locked=true})
bind("SUPER+K", d.exec_cmd("$HOME/.local/lib/hyde/keyboardswitch.sh"), {description="[Utilities] toggle keyboard layout", locked=true})
bind("SUPER+ALT+G", game, {description="[Utilities] game mode"})
bind("SUPER+SHIFT+G", d.exec_cmd("$HOME/.local/lib/hyde/gamelauncher.sh"), {description="[Utilities] open game launcher"})
bind("SUPER+SHIFT+P", d.exec_cmd("hyprpicker -an"), {description="[Utilities|Screen Capture] color picker"})
bind("SUPER+P", d.exec_cmd("$HOME/.local/lib/hyde/screenshot.sh s"), {description="[Utilities|Screen Capture] snip screen"})
bind("SUPER+CTRL+P", d.exec_cmd("$HOME/.local/lib/hyde/screenshot.sh sf"), {description="[Utilities|Screen Capture] freeze and snip screen"})
bind("SUPER+ALT+P", d.exec_cmd("$HOME/.local/lib/hyde/screenshot.sh m"), {description="[Utilities|Screen Capture] print monitor", locked=true})
bind("Print", d.exec_cmd("$HOME/.local/lib/hyde/screenshot.sh p"), {description="[Utilities|Screen Capture] print all monitors", locked=true})
bind("SUPER+ALT+Right", d.exec_cmd("$HOME/.config/hypr/hyde-lua/hyde-picker wallpaper next"), {description="[Theming and Wallpaper] next global wallpaper"})
bind("SUPER+ALT+Left", d.exec_cmd("$HOME/.config/hypr/hyde-lua/hyde-picker wallpaper previous"), {description="[Theming and Wallpaper] previous global wallpaper"})
bind("SUPER+SHIFT+W", d.exec_cmd("$HOME/.config/hypr/hyde-lua/hyde-picker wallpaper"), {description="[Theming and Wallpaper] select a global wallpaper"})
bind("SUPER+ALT+Up", d.exec_cmd("$HOME/.config/hypr/scripts/WaybarLayout.sh next"), {description="[Theming and Wallpaper] next Waybar layout"})
bind("SUPER+ALT+Down", d.exec_cmd("$HOME/.config/hypr/scripts/WaybarLayout.sh previous"), {description="[Theming and Wallpaper] previous Waybar layout"})
bind("SUPER+SHIFT+R", d.exec_cmd("pkill -u $USER -x rofi || $HOME/.config/hypr/hyde-lua/hyde-picker theme"), {description="[Theming and Wallpaper] desktop palette selector"})
bind("SUPER+SHIFT+T", d.exec_cmd("$HOME/.config/hypr/hyde-lua/hyde-picker theme"), {description="[Theming and Wallpaper] select a theme"})
bind("SUPER+SHIFT+Y", d.exec_cmd("pkill -u $USER -x rofi || $HOME/.local/lib/hyde/animations.sh --select && hyprctl reload"), {description="[Theming and Wallpaper] select animations"})
bind("SUPER+SHIFT+U", d.exec_cmd("pkill -u $USER -x rofi || $HOME/.local/lib/hyde/hyprlock.sh --select"), {description="[Theming and Wallpaper] select hyprlock layout"})
bind("SUPER+1", d.focus({workspace="1"}), {description="[Workspaces|Navigation] navigate to workspace 1"})
bind("SUPER+2", d.focus({workspace="2"}), {description="[Workspaces|Navigation] navigate to workspace 2"})
bind("SUPER+3", d.focus({workspace="3"}), {description="[Workspaces|Navigation] navigate to workspace 3"})
bind("SUPER+4", d.focus({workspace="4"}), {description="[Workspaces|Navigation] navigate to workspace 4"})
bind("SUPER+5", d.focus({workspace="5"}), {description="[Workspaces|Navigation] navigate to workspace 5"})
bind("SUPER+6", d.focus({workspace="6"}), {description="[Workspaces|Navigation] navigate to workspace 6"})
bind("SUPER+7", d.focus({workspace="7"}), {description="[Workspaces|Navigation] navigate to workspace 7"})
bind("SUPER+8", d.focus({workspace="8"}), {description="[Workspaces|Navigation] navigate to workspace 8"})
bind("SUPER+9", d.focus({workspace="9"}), {description="[Workspaces|Navigation] navigate to workspace 9"})
bind("SUPER+0", d.focus({workspace="10"}), {description="[Workspaces|Navigation] navigate to workspace 10"})
bind("SUPER+CTRL+Right", d.focus({workspace="r+1"}), {description="[Workspaces|Navigation|Relative workspace] change active workspace forwards"})
bind("SUPER+CTRL+Left", d.focus({workspace="r-1"}), {description="[Workspaces|Navigation|Relative workspace] change active workspace backwards"})
bind("SUPER+CTRL+Down", d.focus({workspace="empty"}), {description="[Workspaces|Navigation] navigate to the nearest empty workspace"})
bind("SUPER+SHIFT+1", w.move({workspace="1", silent=false}), {description="[Workspaces|Move window to workspace] move to workspace 1"})
bind("SUPER+SHIFT+2", w.move({workspace="2", silent=false}), {description="[Workspaces|Move window to workspace] move to workspace 2"})
bind("SUPER+SHIFT+3", w.move({workspace="3", silent=false}), {description="[Workspaces|Move window to workspace] move to workspace 3"})
bind("SUPER+SHIFT+4", w.move({workspace="4", silent=false}), {description="[Workspaces|Move window to workspace] move to workspace 4"})
bind("SUPER+SHIFT+5", w.move({workspace="5", silent=false}), {description="[Workspaces|Move window to workspace] move to workspace 5"})
bind("SUPER+SHIFT+6", w.move({workspace="6", silent=false}), {description="[Workspaces|Move window to workspace] move to workspace 6"})
bind("SUPER+SHIFT+7", w.move({workspace="7", silent=false}), {description="[Workspaces|Move window to workspace] move to workspace 7"})
bind("SUPER+SHIFT+8", w.move({workspace="8", silent=false}), {description="[Workspaces|Move window to workspace] move to workspace 8"})
bind("SUPER+SHIFT+9", w.move({workspace="9", silent=false}), {description="[Workspaces|Move window to workspace] move to workspace 9"})
bind("SUPER+SHIFT+0", w.move({workspace="10", silent=false}), {description="[Workspaces|Move window to workspace] move to workspace 10"})
bind("SUPER+CTRL+ALT+Right", w.move({workspace="r+1", silent=false}), {description="[Workspaces] move window to next relative workspace"})
bind("SUPER+CTRL+ALT+Left", w.move({workspace="r-1", silent=false}), {description="[Workspaces] move window to previous relative workspace"})
bind("SUPER+mouse_down", d.focus({workspace="e+1"}), {description="[Workspaces|Navigation] next workspace"})
bind("SUPER+mouse_up", d.focus({workspace="e-1"}), {description="[Workspaces|Navigation] previous workspace"})
bind("SUPER+SHIFT+S", w.move({workspace="special", silent=false}), {description="[Workspaces|Navigation|Special workspace] move to scratchpad"})
bind("SUPER+ALT+S", w.move({workspace="special", silent=true}), {description="[Workspaces|Navigation|Special workspace] move to scratchpad (silent)"})
bind("SUPER+S", d.workspace.toggle_special(), {description="[Workspaces|Navigation|Special workspace] toggle scratchpad"})
bind("SUPER+ALT+1", w.move({workspace="1", silent=true}), {description="[Workspaces|Navigation|Move window silently] move to workspace 1  (silent)"})
bind("SUPER+ALT+2", w.move({workspace="2", silent=true}), {description="[Workspaces|Navigation|Move window silently] move to workspace 2  (silent)"})
bind("SUPER+ALT+3", w.move({workspace="3", silent=true}), {description="[Workspaces|Navigation|Move window silently] move to workspace 3  (silent)"})
bind("SUPER+ALT+4", w.move({workspace="4", silent=true}), {description="[Workspaces|Navigation|Move window silently] move to workspace 4  (silent)"})
bind("SUPER+ALT+5", w.move({workspace="5", silent=true}), {description="[Workspaces|Navigation|Move window silently] move to workspace 5  (silent)"})
bind("SUPER+ALT+6", w.move({workspace="6", silent=true}), {description="[Workspaces|Navigation|Move window silently] move to workspace 6  (silent)"})
bind("SUPER+ALT+7", w.move({workspace="7", silent=true}), {description="[Workspaces|Navigation|Move window silently] move to workspace 7  (silent)"})
bind("SUPER+ALT+8", w.move({workspace="8", silent=true}), {description="[Workspaces|Navigation|Move window silently] move to workspace 8  (silent)"})
bind("SUPER+ALT+9", w.move({workspace="9", silent=true}), {description="[Workspaces|Navigation|Move window silently] move to workspace 9  (silent)"})
bind("SUPER+ALT+0", w.move({workspace="10", silent=true}), {description="[Workspaces|Navigation|Move window silently] move to workspace 10 (silent)"})
bind("SUPER+SHIFT+B", d.exec_cmd("$HOME/.config/hypr/hyde-lua/hyde-picker bar"), {description="[Theming and Wallpaper] Waybar colors only"})
bind("SUPER+ALT+B", d.exec_cmd("$HOME/.config/hypr/scripts/WaybarStyles.sh"), {description="[Theming and Wallpaper] Waybar style"})
bind("SUPER+CTRL+B", d.exec_cmd("$HOME/.config/hypr/scripts/Borders.py"), {description="[Theming and Wallpaper] border motion, colors and tile spacing"})
bind("SUPER+CTRL+SHIFT+B", d.exec_cmd("$HOME/.config/hypr/scripts/Borders.py next"), {description="[Theming and Wallpaper] next border animation"})
bind("SUPER+ALT+V", d.exec_cmd("$HOME/.local/bin/glass-viz toggle"), {description="[Audio] toggle desktop visualizer"})
bind("SUPER+CTRL+V", d.exec_cmd("$HOME/.local/bin/glass-viz menu"), {description="[Audio] select visualizer mode"})
bind("SUPER+CTRL+SHIFT+V", d.exec_cmd("$HOME/.local/bin/glass-viz next"), {description="[Audio] next visualizer mode"})
