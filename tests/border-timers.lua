local mode, last, timer, events, count = "cycle", nil, nil, {}, 0
local monitors = {}
local real_open = io.open
io.open = function(name, access)
    if name:match("/glass%-hypr/borders$") then
        return {read=function() return mode.." normal 2 10 89dceb b4befe cba6f7 545d78" end,
                close=function() end}
    end
    return real_open(name, access)
end
hl = {
    curve=function() end,
    animation=function(a) if a.leaf == "borderangle" then last = a.style end end,
    config=function(c)
        if c.general.col.active_border then last = c.general.col.active_border.colors end
    end,
    get_config=function() return true end,
    get_monitors=function() return monitors end,
    on=function(name, f) events[name]=f end,
    timer=function(callback, opts)
        count = count+1
        timer={callback=callback, timeout=opts.timeout, enabled=true,
               set_timeout=function(self, n) self.timeout=n end,
               set_enabled=function(self, b) self.enabled=b end}
        return timer
    end,
}
dofile("home/.config/hypr/hyde-lua/borders.lua")
assert(not timer)
monitors = {1}
events["hyprland.start"]()
assert(timer.enabled and timer.timeout == 1800 and last[1] == "rgba(89dcebff)")
timer.callback()
assert(last[1] == "rgba(b4befeff)")
mode = "still"
glass_borders.apply()
assert(not timer.enabled)
mode = "breathe"
glass_borders.apply()
assert(timer.enabled and count == 1 and #last == 3)
timer.callback()
assert(last[1] == "rgba(89dceb66)")
monitors = {}
events["monitor.removed"]()
assert(not timer.enabled)
monitors = {1}
events["monitor.added"]()
assert(timer.enabled)
glass_borders.pause()
assert(last == "once" and not timer.enabled)
events["config.unload"]()
print("Simulated border timer transitions passed")
