--!strict
-- Builds the simulator map blockout offline with Lune's Roblox API and checks the result.
--   lune run tools/roblox/export_sim_map
-- Writes assets/roblox/SimulatorMap_blockout.rbxm (drag into Studio to inspect in edit mode). The server
-- rebuilds the map from MapConfig at runtime anyway, so this file is a convenience, never the source of truth.
local roblox = require("@lune/roblox")
local fs = require("@lune/fs")

local MapConfig = require("../../src/simulator/shared/Config/MapConfig")
local MapLayout = require("../../src/simulator/shared/Map/MapLayout")
local MapBuilder = require("../../src/simulator/server/Map/MapBuilder")

local api = {
	Instance = roblox.Instance,
	Vector3 = roblox.Vector3,
	CFrame = roblox.CFrame,
	Color3 = roblox.Color3,
	UDim2 = roblox.UDim2,
	Font = roblox.Font,
	Enum = roblox.Enum,
}

local layout = MapLayout.compute(MapConfig)
local holder = roblox.Instance.new("Model")
local root = MapBuilder.build(layout, holder, api)

local parts, unanchored, spawns, labels = 0, 0, 0, 0
for _, d in root:GetDescendants() do
	if d:IsA("BasePart") then
		parts += 1
		if not d.Anchored then
			unanchored += 1
		end
		if d.ClassName == "SpawnLocation" then
			spawns += 1
		end
	elseif d.ClassName == "SurfaceGui" then
		labels += 1
	end
end
assert(parts == #layout.parts, "part count mismatch")
assert(unanchored == 0, "unanchored parts: " .. unanchored)
assert(spawns == 6, "expected 6 spawns, got " .. spawns)

fs.writeFile("assets/roblox/SimulatorMap_blockout.rbxm", roblox.serializeModel({ root }))
print(string.format("Built %s: %d parts (all anchored), %d spawns, %d labels -> assets/roblox/SimulatorMap_blockout.rbxm",
	root.Name, parts, spawns, labels))
