--!strict
-- Server-authoritative state machine for the Grand Dimension Gate (timings from Generated.GateSpec).
-- It only replicates *which* state the gate is in and when it started, as attributes on the gate model:
--   GateState (string), GateStateStart (number, Workspace:GetServerTimeNow()), GateDestination (string)
-- The client GateAnimator turns that into ring rotation / energy / portal visuals. No travel or gameplay here.
local Workspace = game:GetService("Workspace")
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local GateSpec = require(Shared.Generated.GateSpec) :: any
local WorldRegistry = require(Shared.WorldRegistry)

local GateController = {}

local durations: { [string]: number } = {}
for _, s in GateSpec.states do
	durations[s.state] = s.duration_s
end

local SEQUENCE_OPEN = { "activation", "ring_rotation", "energy_buildup", "portal_opening", "active" }
local gate: Instance? = nil
local runId = 0

local function setState(state: string)
	if not gate then
		return
	end
	gate:SetAttribute("GateState", state)
	gate:SetAttribute("GateStateStart", Workspace:GetServerTimeNow())
end

function GateController.bind(model: Instance)
	gate = model
	setState("standby")
end

function GateController.state(): string?
	return gate and gate:GetAttribute("GateState") :: string?
end

-- Plays activation -> ... -> active. Returns false if the destination is unknown or the gate is busy.
function GateController.open(destinationId: string): boolean
	if not gate or GateController.state() ~= "standby" then
		return false
	end
	if not WorldRegistry.get(destinationId) then
		return false
	end
	gate:SetAttribute("GateDestination", destinationId)
	runId += 1
	local myRun = runId
	task.spawn(function()
		for _, st in SEQUENCE_OPEN do
			if runId ~= myRun then
				return
			end
			setState(st)
			if st ~= "active" then
				task.wait(durations[st])
			end
		end
	end)
	return true
end

function GateController.shutdown()
	if not gate or GateController.state() == "standby" then
		return
	end
	runId += 1
	local myRun = runId
	setState("shutdown")
	task.delay(durations.shutdown, function()
		if runId == myRun then
			setState("standby")
		end
	end)
end

return GateController
