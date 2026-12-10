--!strict
-- Builds the simulator map blockout offline with Lune's Roblox API and checks the result.
--   lune run tools/roblox/export_sim_map
--   lune run tools/roblox/export_sim_map -- --bake assets/roblox/SnipeForAI_Simulator.rbxl
-- Writes assets/manifests/simulator/SimulatorMap_layout.json and assets/roblox/SimulatorMap_blockout.rbxm (drag into Studio to inspect in edit mode). With --bake it also
-- puts the map into Workspace of a Rojo-built place file. The server rebuilds the map from MapConfig at runtime
-- anyway, so both are conveniences, never the source of truth.
local roblox = require("@lune/roblox")
local fs = require("@lune/fs")
local process = require("@lune/process")
local serde = require("@lune/serde")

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

-- Shared layout manifest: the Blender master map (tools/blender/build_sim_map.py) is built from this file, so the
-- Roblox greybox and the .blend always agree. Roblox coordinates (Y up), part centres and sizes in studs.
fs.writeDir("assets/manifests/simulator")
fs.writeFile("assets/manifests/simulator/SimulatorMap_layout.json", serde.encode("json", layout, true))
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

local bakeIndex = table.find(process.args, "--bake")
if bakeIndex then
	local placePath = assert(process.args[bakeIndex + 1], "--bake needs a place file path")
	local game = roblox.deserializePlace(fs.readFile(placePath))
	local workspace = game:GetService("Workspace")
	local old = workspace:FindFirstChild(MapConfig.RootName)
	if old then
		old:Destroy()
	end
	MapBuilder.build(layout, workspace, api)
	fs.writeFile(placePath, roblox.serializePlace(game))
	print("Baked the map into " .. placePath)
end
