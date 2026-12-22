local root = os.getenv("HOME") .. "/.config/hypr/"
for _, name in ipairs({"environment", "appearance", "animations", "borders", "rules", "bindings", "startup"}) do
    dofile(root .. "hyde-lua/" .. name .. ".lua")
end
