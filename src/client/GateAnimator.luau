--!strict
-- Client-side visuals for the Grand Dimension Gate, driven by the attributes GateController replicates.
-- Expects the imported gate parts (names from the FBX export) somewhere under the gate model:
--   ANIM_Gate_RingA/B/C, ANIM_Gate_Portal, ANIM_Gate_Generator*, ANIM_Gate_Beacon*
-- Ring speeds / energy / portal scale are interpolated per state from Generated.GateSpec.
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local GateSpec = require(Shared.Generated.GateSpec) :: any
local CinematicSettings = require(script.Parent.CinematicSettings)

local GateAnimator = {}

type StateSpec = { state: string, duration_s: number, ring_speed_turns_per_s: { [string]: number },
	energy_emission: number, portal_scale: number, loop: boolean }

local specs: { [string]: StateSpec } = {}
local order: { string } = {}
for _, s in GateSpec.states do
	specs[s.state] = s
	table.insert(order, s.state)
end
local function previous(state: string): StateSpec
	local i = table.find(order, state) or 1
	return specs[order[math.max(1, i - 1)]]
end

-- Gate forward axis in Roblox space: Blender +Y (gate normal) -> Roblox -Z.
local AXIS = Vector3.zAxis

function GateAnimator.start(gate: Instance): () -> ()
	local rings: { [string]: { part: BasePart, base: CFrame, angle: number } } = {}
	for _, n in { "RingA", "RingB", "RingC" } do
		local p = gate:FindFirstChild("ANIM_Gate_" .. n, true)
		if p and p:IsA("BasePart") then
			rings[n] = { part = p, base = p.CFrame, angle = 0 }
		end
	end
	local portal = gate:FindFirstChild("ANIM_Gate_Portal", true) :: BasePart?
	local portalSize = portal and portal.Size or Vector3.one
	local glows: { BasePart } = {}
	local beacons: { BasePart } = {}
	for _, d in gate:GetDescendants() do
		if d:IsA("BasePart") then
			if string.find(d.Name, "ANIM_Gate_Generator", 1, true) then
				table.insert(glows, d)
			elseif string.find(d.Name, "ANIM_Gate_Beacon", 1, true) then
				table.insert(beacons, d)
			end
		end
	end

	local conn = RunService.RenderStepped:Connect(function(dt)
		local state = (gate:GetAttribute("GateState") :: string?) or "standby"
		local t0 = (gate:GetAttribute("GateStateStart") :: number?) or 0
		local spec, prev = specs[state], previous(state)
		if not spec then
			return
		end
		local settings = CinematicSettings.get()
		local alpha = if spec.loop then 1 else math.clamp((Workspace:GetServerTimeNow() - t0) / spec.duration_s, 0, 1)
		local e = alpha * alpha * (3 - 2 * alpha) -- smoothstep
		local speedScale = if settings.reducedMotion then 0.25 else 1
		for n, r in rings do
			local v0 = prev.ring_speed_turns_per_s[n] or 0
			local v1 = spec.ring_speed_turns_per_s[n] or 0
			r.angle += (v0 + (v1 - v0) * e) * speedScale * math.pi * 2 * dt
			local c = r.base.Position
			r.part.CFrame = CFrame.new(c) * CFrame.fromAxisAngle(AXIS, r.angle) * (CFrame.new(c):Inverse() * r.base)
		end
		local energy = prev.energy_emission + (spec.energy_emission - prev.energy_emission) * e
		local k = math.clamp(energy / 18, 0, 1)
		for _, g in glows do
			g.Transparency = 0.6 * (1 - k)
		end
		local blinkOn = state ~= "standby"
		for _, b in beacons do
			if not blinkOn then
				b.Transparency = 0.7
			elseif settings.reducedFlashing then
				b.Transparency = 0.35 + 0.35 * math.sin(os.clock() * math.pi) -- slow fade
			else
				b.Transparency = if (os.clock() * 4) % 1 < 0.5 then 0 else 0.8
			end
		end
		if portal then
			local ps = prev.portal_scale + (spec.portal_scale - prev.portal_scale) * e
			portal.Transparency = if ps < 0.02 then 1 else 0.15
			portal.Size = Vector3.new(portalSize.X * math.max(ps, 0.01), portalSize.Y * math.max(ps, 0.01), portalSize.Z)
		end
	end)
	return function()
		conn:Disconnect()
	end
end

return GateAnimator
