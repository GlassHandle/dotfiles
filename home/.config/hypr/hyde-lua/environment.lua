local home = os.getenv("HOME")
local path = os.getenv("PATH") or "/usr/bin"
for _, dir in ipairs({"/.local/lib/hyde", "/.local/bin"}) do
    if not (":" .. path .. ":"):find(":" .. home .. dir .. ":", 1, true) then
        path = home .. dir .. ":" .. path
    end
end
for key,value in pairs({
    PATH=path, XDG_CONFIG_HOME=home.."/.config", XDG_STATE_HOME=home.."/.local/state",
    XDG_DATA_HOME=home.."/.local/share", XDG_CACHE_HOME=home.."/.cache",
    XDG_CURRENT_DESKTOP="Hyprland", XDG_SESSION_TYPE="wayland", XDG_SESSION_DESKTOP="Hyprland",
    QT_AUTO_SCREEN_SCALE_FACTOR="1", QT_QPA_PLATFORM="wayland;xcb", QT_QPA_PLATFORMTHEME="qt6ct",
    QT_WAYLAND_DISABLE_WINDOWDECORATION="1", MOZ_ENABLE_WAYLAND="1", GDK_SCALE="1",
    ELECTRON_OZONE_PLATFORM_HINT="auto",
    HYPRLAND_CONFIG=home.."/.config/hypr/hyprland.lua",
    LIB_DIR=home.."/.local/lib", SHARE_DIR=home.."/.local/share",
    TERMINAL="kitty", LOCKSCREEN="hyprlock",
}) do hl.env(key, value) end
