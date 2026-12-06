--!strict
-- Assembles a showcase/preview Model of a character from imported MeshParts + its generated manifest.
-- Expected source layout (created by a human importing the FBX files with Studio's 3D Importer):
--   ReplicatedStorage.CharacterMeshes.<ID>.<PartName>   (MeshParts named exactly as manifest parts[].name)
-- Joints become Motor6Ds at the manifest joint positions so Phase 03 animation can drive them.
-- Not yet verified in Studio: no meshes have been uploaded/imported in Phase 02.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Types = require(script.Parent.Types)

local CharacterAssembler = {}

local function v3(t: { number }): Vector3
	return Vector3.new(t[1], t[2], t[3])
end

function CharacterAssembler.build(manifest: Types.ModelManifest, mutation: string?): Model?
	local root = ReplicatedStorage:FindFirstChild("CharacterMeshes")
	local src = root and root:FindFirstChild(manifest.id)
	if not src then
		warn(`[CharacterAssembler] meshes for {manifest.id} not imported under ReplicatedStorage.CharacterMeshes`)
		return nil
	end
	local model = Instance.new("Model")
	model.Name = manifest.id
	local boneParts: { [string]: BasePart } = {}
	local spec = manifest.materials[mutation or "standard"] or manifest.materials.standard

	for _, p in manifest.parts do
		local template = src:FindFirstChild(p.name)
		if template and template:IsA("MeshPart") then
			local mp = template:Clone()
			mp.Anchored = false
			mp.CanCollide = false
			mp.CFrame = CFrame.new(v3(p.center))
			if p.glow then
				local role = spec and p.roles[1] and spec[p.roles[1]]
				mp.Material = (role and role.roblox == "ForceField") and Enum.Material.ForceField or Enum.Material.Neon
				if role then
					mp.Color = Color3.fromHex(role.hex)
				end
			end
			mp.Parent = model
			local main = boneParts[p.bone]
			if main == nil then
				boneParts[p.bone] = mp
			else
				local w = Instance.new("WeldConstraint")
				w.Part0, w.Part1 = main, mp
				w.Parent = mp
			end
		end
	end

	-- invisible anchor parts for bones without geometry (e.g. floating_intelligence legs) + collision proxies
	for _, j in manifest.joints do
		if boneParts[j.bone] == nil then
			local p = Instance.new("Part")
			p.Name = j.bone
			p.Size = Vector3.new(0.2, 0.2, 0.2)
			p.Transparency = 1
			p.CanCollide = false
			p.CFrame = CFrame.new((v3(j.joint) + v3(j.tail)) / 2)
			p.Parent = model
			boneParts[j.bone] = p
		end
	end

	for _, j in manifest.joints do
		local part1 = boneParts[j.bone]
		local part0 = j.parent and boneParts[j.parent]
		if part0 and part1 and part0 ~= part1 then
			local at = CFrame.new(v3(j.joint))
			local m = Instance.new("Motor6D")
			m.Name = j.bone
			m.Part0, m.Part1 = part0, part1
			m.C0 = part0.CFrame:Inverse() * at
			m.C1 = part1.CFrame:Inverse() * at
			m.Parent = part0
		end
	end

	for _, a in manifest.attachments do
		local host = a.bone and boneParts[a.bone] or boneParts.HumanoidRootPart or boneParts.LowerTorso
		if host then
			local att = Instance.new("Attachment")
			att.Name = a.name
			att.WorldPosition = v3(a.position)
			att.Parent = host
		end
	end

	local rootPart = boneParts.HumanoidRootPart
	if rootPart then
		model.PrimaryPart = rootPart
	end
	return model
end

return table.freeze(CharacterAssembler)
