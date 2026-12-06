--!strict
-- Read-only access to character definitions and model manifests (generated data). No gameplay.
local Types = require(script.Parent.Types)
local Generated = script.Parent.Parent.Generated
local Data = require(Generated.CharacterRegistryData) :: any

local CharacterRegistry = {}

local byId: { [string]: Types.Definition } = {}
local byKey: { [string]: Types.Definition } = {}
for _, def in Data.characters do
	byId[def.id] = def
	byKey[def.key] = def
end

function CharacterRegistry.get(idOrKey: string): Types.Definition?
	return byId[idOrKey] or byKey[idOrKey]
end

function CharacterRegistry.all(): { Types.Definition }
	return Data.characters
end

function CharacterRegistry.filter(field: "faction" | "rarity" | "rigFamily" | "class", value: string): { Types.Definition }
	local out = {}
	for _, def in Data.characters do
		if (def :: any)[field] == value then
			table.insert(out, def)
		end
	end
	return out
end

-- Model manifest for a modeled character, or nil if it has not been built/exported yet.
function CharacterRegistry.model(idOrKey: string): Types.ModelManifest?
	local def = CharacterRegistry.get(idOrKey)
	if not def or def.model.status ~= "modeled" then
		return nil
	end
	local mod = Generated:FindFirstChild("Character_" .. string.upper(def.key))
	if not mod or not mod:IsA("ModuleScript") then
		return nil
	end
	return require(mod) :: any
end

-- Validates a player-owned instance against its definition (shape only; persistence is a later phase).
function CharacterRegistry.validateInstance(inst: Types.OwnedCharacter): (boolean, string?)
	local def = byId[inst.definitionId]
	if not def then
		return false, "unknown definitionId"
	end
	if inst.evolutionStage < 1 or inst.evolutionStage > def.evolution.maxStage then
		return false, "evolutionStage out of range"
	end
	if not table.find(def.mutations, inst.mutation) then
		return false, "mutation not supported"
	end
	return true, nil
end

return table.freeze(CharacterRegistry)
