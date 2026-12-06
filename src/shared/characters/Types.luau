--!strict
-- Character data model. Static DEFINITIONS (shared, read-only, generated from the roster) are kept strictly
-- separate from player-owned INSTANCES (per-player save data). No gameplay logic lives here.

export type Rarity = "common" | "uncommon" | "rare" | "epic" | "legendary" | "mythic" | "ascended" | "singularity"
export type Mutation = "standard" | "chrome" | "golden" | "neon" | "glitched" | "corrupted" | "celestial" | "quantum" | "singularity"
export type RigFamily = "standard_humanoid" | "heavy_humanoid" | "agile_humanoid" | "floating_intelligence" | "compact"
	| "drone" | "quadruped" | "heavy_mech" | "colossal_boss"

export type Stats = { health: number, power: number, speed: number, intellect: number, defense: number }

export type Definition = {
	id: string, -- "AI_0001" (permanent)
	key: string, -- "nexus"
	displayName: string,
	faction: string,
	class: string,
	rarity: Rarity,
	rigFamily: RigFamily,
	heightStuds: number,
	baseStats: Stats,
	abilities: { passive: string, active: { string }, ultimate: string },
	evolution: { maxStage: number, stages: { string } },
	mutations: { Mutation },
	model: { status: string, manifest: string?, source: string?, assetIds: { [string]: number }? },
	ipReview: string,
}

-- Player-owned copy of a character. Persisted per player; references a Definition by id only.
export type OwnedCharacter = {
	uid: string, -- unique per owned copy (GUID)
	definitionId: string, -- Definition.id
	level: number,
	xp: number,
	evolutionStage: number, -- 1..Definition.evolution.maxStage
	mutation: Mutation,
	nickname: string?,
	acquiredAt: number, -- os.time()
	locked: boolean,
	schemaVersion: number,
}

export type Part = {
	name: string, bone: string, glow: boolean, file: string, tris: number,
	center: { number }, size: { number }, roles: { string }, roblox_material: string, asset_id: number?,
}
export type Joint = { bone: string, parent: string?, joint: { number }, tail: { number } }
export type Attachment = { name: string, bone: string?, purpose: string?, position: { number } }

export type ModelManifest = {
	id: string, tier: string, height_studs: number, rig_family: string, stage: number,
	parts: { Part }, joints: { Joint }, attachments: { Attachment },
	collision: { { name: string, bone: string, center: { number }, axis: { number }, size: { number } } },
	textures: { [string]: { color: string, metalness: string, roughness: string } },
	materials: { [string]: { [string]: any } },
	status: { [string]: any },
}

return nil
