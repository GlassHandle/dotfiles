hl.monitor({output="", mode="preferred", position="auto", scale="auto"})
local active = {colors={"rgba(89dcebff)","rgba(b4befeff)","rgba(cba6f7ff)"}, angle=35}
local inactive = "rgba(545d7880)"
hl.config({
    general = {
        -- gaps_in applies to each facing edge. Two 5 px edges leave a 10 px gap.
        layout="dwindle", gaps_in=5, gaps_out=10, border_size=3,
        snap={enabled=true}, resize_on_border=true,
        col={active_border=active, inactive_border=inactive},
    },
    decoration = {
        -- Opacity ranges from 0 to 1. Application rules can override these values.
        rounding=12, dim_special=0.32, active_opacity=0.90, inactive_opacity=0.75,
        fullscreen_opacity=1,
        blur={enabled=false, size=6, passes=3, special=true,
            new_optimizations=true, ignore_opacity=true, xray=false},
        shadow={enabled=true, range=16, render_power=3, sharp=false, color="rgba(090b1880)"},
    },
    group = {
        col={border_active=active, border_locked_active="rgba(f5c2e7ff)",
             border_inactive=inactive, border_locked_inactive="rgba(7e6686aa)"},
        groupbar={enabled=true, gradients=true, render_titles=true, font_size=10,
            font_family="JetBrainsMono Nerd Font", font_weight_inactive="normal",
            font_weight_active="semibold",
            col={active="rgba(b4befef5)",inactive="rgba(24283bde)",
                 locked_active="rgba(f5c2e7ee)",locked_inactive="rgba(47374dee)"},
            text_color="rgba(11111bff)", text_color_inactive="rgba(cdd6f4ff)"},
    },
    input={accel_profile="flat", numlock_by_default=true, touchpad={natural_scroll=true}},
    dwindle={preserve_split=true}, master={new_status="master"},
    misc={vrr=0,disable_hyprland_logo=true,disable_splash_rendering=true,force_default_wallpaper=0,
          anr_missed_pings=5,allow_session_lock_restore=true,font_family="Cantarell"},
    xwayland={force_zero_scaling=true}, cursor={no_hardware_cursors=2},
})
for _,g in ipairs({{3,"vertical"},{4,"horizontal"}}) do
    hl.gesture({fingers=g[1],direction=g[2],action="workspace"})
end
hl.gesture({fingers=3,direction="pinchin",action="float",mode="tile"})
hl.gesture({fingers=3,direction="pinchout",action="float",mode="float"})
