--!strict
-- Server bootstrap for Phase 01 (world foundation only: no gameplay, no remotes).
-- The place decides which world it hosts via Workspace attribute "SFA_World" (default NexusPrime).
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local WorldRegistry = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared").WorldRegistry)
local WorldAssembler = require(script.WorldAssembler)
local LightingController = require(script.LightingController)
local GateController = require(script.GateController)

local worldId = (Workspace:GetAttribute("SFA_World") :: string?) or "NexusPrime"
local world = WorldRegistry.get(worldId)
assert(world, "Unknown SFA_World " .. worldId)

WorldAssembler.assemble(worldId)
LightingController.apply(world.lighting_profile)

if worldId == "NexusPrime" then
	-- Imported gate meshes are expected under Workspace.NexusPrime.DimensionGate (see ASSET_PIPELINE.md).
	local root = Workspace:WaitForChild("NexusPrime")
	local gateModel = root:FindFirstChild("DimensionGate")
	if gateModel then
		GateController.bind(gateModel)
		-- Studio-only preview hook: set Workspace attribute SFA_DebugGate to "open" / "shutdown".
		if RunService:IsStudio() then
			Workspace:GetAttributeChangedSignal("SFA_DebugGate"):Connect(function()
				local cmd = Workspace:GetAttribute("SFA_DebugGate")
				if cmd == "open" then
					GateController.open("ForgottenNetwork")
				elseif cmd == "shutdown" then
					GateController.shutdown()
				end
			end)
		end
	else
		warn("[SFA] Workspace.NexusPrime.DimensionGate not found; gate controller idle")
	end
end
