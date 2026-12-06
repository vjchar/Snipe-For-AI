--!strict
-- Client bootstrap for Phase 01: gate visuals + the arrival cinematic. No gameplay.
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")

local GateAnimator = require(script.GateAnimator)
local CinematicPlayer = require(script.CinematicPlayer)

local worldId = (Workspace:GetAttribute("SFA_World") :: string?) or "NexusPrime"
local ARRIVAL = { NexusPrime = "01", ForgottenNetwork = "06" }

task.spawn(function()
	local root = Workspace:WaitForChild(worldId, 30)
	if worldId == "NexusPrime" and root then
		local gate = root:WaitForChild("DimensionGate", 30)
		if gate then
			GateAnimator.start(gate)
		end
	end
end)

local player = Players.LocalPlayer
local function onCharacter(_char: Model)
	-- Arrival cinematic once per session (persistence of "seen" is a later-phase DataStore task).
	if player:GetAttribute("SFA_SeenArrival") then
		return
	end
	player:SetAttribute("SFA_SeenArrival", true)
	task.wait(1)
	local id = ARRIVAL[worldId]
	if id then
		CinematicPlayer.play(id)
	end
end
if player.Character then
	task.spawn(onCharacter, player.Character)
end
player.CharacterAdded:Connect(onCharacter)
