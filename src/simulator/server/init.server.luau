--!strict
-- Simulator server bootstrap (Simulator Phase 1: map blockout only, no gameplay).
-- Builds Workspace.SimulatorMap from MapConfig. The map is generated, so any existing copy (for example one
-- baked in edit mode for inspection) is replaced to keep MapConfig the single source of truth.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local SimShared = ReplicatedStorage:WaitForChild("SimShared")
local MapConfig = require(SimShared:WaitForChild("Config"):WaitForChild("MapConfig"))
local MapLayout = require(SimShared:WaitForChild("Map"):WaitForChild("MapLayout"))
local MapBuilder = require(script:WaitForChild("Map"):WaitForChild("MapBuilder"))

local existing = Workspace:FindFirstChild(MapConfig.RootName)
if existing and not MapConfig.RebuildOnServerStart then
	return
end
if existing then
	existing:Destroy()
end

local layout = MapLayout.compute(MapConfig)
MapBuilder.build(layout, Workspace)
local active = 0
for _, z in layout.zones do
	if z.status == "active" then
		active += 1
	end
end
print(string.format("[SFA Sim] Map built: %d parts, %d active zones", #layout.parts, active))
