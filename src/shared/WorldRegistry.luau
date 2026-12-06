--!strict
-- Typed access to the world registry (data generated from assets/manifests/world_registry.json).
local Data = require(script.Parent.Generated.WorldRegistryData)

export type WorldStatus = "built" | "planned"
export type World = {
	id: string,
	order: number,
	name: string,
	status: WorldStatus,
	theme: string,
	lighting_profile: string,
	gate_color: string?,
	recommended_power: number?,
	hazards: { string }?,
	boss_concept: string?,
}

local WorldRegistry = {}

local byId: { [string]: World } = {}
local ordered: { World } = {}
byId[Data.hub.id] = Data.hub
for _, w in Data.dimensions do
	byId[w.id] = w
	table.insert(ordered, w)
end
table.sort(ordered, function(a, b)
	return a.order < b.order
end)

function WorldRegistry.hub(): World
	return Data.hub
end

function WorldRegistry.get(id: string): World?
	return byId[id]
end

-- Dimensions reachable through the Grand Dimension Gate, in progression order.
function WorldRegistry.dimensions(): { World }
	return table.clone(ordered)
end

function WorldRegistry.isBuilt(id: string): boolean
	local w = byId[id]
	return w ~= nil and w.status == "built"
end

return WorldRegistry
