local state = os.getenv("HOME") .. "/.local/state/glass-hypr/borders"
-- Motion, speed, width, tile spacing, three gradient stops and the inactive color.
local defaults = {"prism", "normal", "3", "10", "89dceb", "b4befe", "cba6f7", "545d78"}
local modes = {orbit=true, cycle=true, corner=true, twin=true, vibrate=true,
               comet=true, prism=true, breathe=true, still=true, solid=true}
local speeds = {slow=2, normal=1, quick=0.6}
local function settings()
    local f = io.open(state, "r")
    if not f then return defaults end
    local s = {}
    for token in (f:read(128) or ""):gmatch("%S+") do s[#s+1] = token end
    f:close()
    if #s ~= 8 or not modes[s[1]] or not speeds[s[2]]
       or not s[3]:match("^[1-5]$") or not ({["6"]=1,["10"]=1,["14"]=1,["18"]=1})[s[4]]
       then return defaults end
    for i=5,8 do
        if not s[i]:match("^%x%x%x%x%x%x$") then return defaults end
    end
    return s
end

local function curve(name, a,b,c,d)
    hl.curve(name, {type="bezier", points={{a,b},{c,d}}})
end
curve("glassLinear", 0,0,1,1)
curve("glassWobble", 0.20,1.48,0.80,-0.48)
curve("glassEase", 0.42,0,0.58,1)

local function active(gradient)
    hl.config({general={col={active_border=gradient}}, group={col={border_active=gradient}}})
end

local function color(hex, alpha)
    return "rgba(" .. hex .. (alpha or "ff") .. ")"
end

local function angle(loop, duration, bezier)
    hl.animation({leaf="borderangle", enabled=loop, speed=duration or 1,
                  bezier=bezier or "glassLinear", style=loop and "loop" or "once"})
end

local timer, tick, paused, interval
local function sync_timer()
    if paused or not tick or #hl.get_monitors() == 0 then
        if timer then timer:set_enabled(false) end
        return
    end
    if not timer then
        timer = hl.timer(function() if tick and not paused then tick() end end,
                         {timeout=interval, type="repeat"})
    else
        timer:set_timeout(interval)
        timer:set_enabled(true)
    end
end
hl.on("hyprland.start", sync_timer)
hl.on("monitor.added", sync_timer)
hl.on("monitor.removed", sync_timer)
hl.on("config.unload", function() if timer then timer:set_enabled(false) end end)

glass_borders = {}
function glass_borders.pause()
    paused = true
    if timer then timer:set_enabled(false) end
    angle(false)
end

function glass_borders.apply()
    if paused then return end
    if timer then timer:set_enabled(false) end
    tick = nil
    local s = settings()
    local mode, scale = s[1], speeds[s[2]]
    local gap = tonumber(s[4])
    local muted = color(s[8], "80")
    hl.config({general={border_size=tonumber(s[3]), gaps_in=gap//2, gaps_out=gap,
                        col={inactive_border=muted}}, group={col={border_inactive=muted}}})
    local a,b,c = color(s[5]), color(s[6]), color(s[7])
    local dim = color(s[5],"44")
    local gradients = {
        orbit={a,b,c}, corner={dim,dim,dim,dim,dim,dim,dim,b,c,a},
        twin={a,b,dim,dim,dim,dim,dim,dim,b,c},
        vibrate={a,c,a,c,a,c,a}, comet={dim,dim,dim,dim,c,b,a,dim,dim,dim},
        prism={a,b,c,b,a,b,c}, still={a,b,c}, solid={a},
    }
    local enabled = hl.get_config("animations.enabled") ~= false
    local timed = enabled and (mode == "cycle" or mode == "breathe")
    local loop = enabled and gradients[mode] ~= nil and mode ~= "still" and mode ~= "solid"
    local duration = ({vibrate=14,corner=42,twin=48,comet=36,prism=50})[mode] or 30
    angle(loop, duration*scale, mode == "vibrate" and "glassWobble" or "glassLinear")
    interval = math.floor(1800*scale)
    hl.animation({leaf="border", enabled=enabled, speed=timed and interval/100 or 1.5,
                  bezier=timed and "glassEase" or "glassLinear"})
    if not timed then
        active({colors=gradients[mode] or {a,b,c}, angle=35})
        return
    end

    local steps = mode == "cycle" and {{a},{b},{c}} or
        {{a,b,c},{color(s[5],"66"),color(s[6],"66"),color(s[7],"66")}}
    local index = 0
    tick = function()
        index = index % #steps + 1
        active({colors=steps[index], angle=35})
    end
    tick()
    sync_timer()
end
glass_borders.apply()
