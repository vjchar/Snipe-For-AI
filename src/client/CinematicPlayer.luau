--!strict
-- Plays camera cinematics exported from Blender (Generated.Cinematics, keys in Roblox space).
-- Guarantees: skippable (Space / gamepad B / Skip button), honours CinematicSettings, and ALWAYS restores
-- the camera and player controls (on end, skip, character death or error).
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Coords = require(Shared.Coords)
local Cinematics = require(Shared.Generated.Cinematics) :: any
local CinematicSettings = require(script.Parent.CinematicSettings)

type Key = { t: number, position: { number }, look_at: { number }, fov_hint_mm: number }
export type EventHandler = (event: { [string]: any }, settings: CinematicSettings.Settings) -> ()

local CinematicPlayer = {}
local playing = false
local SKIP_ACTION = "SFA_SkipCinematic"

local function getControls(): any
	local player = Players.LocalPlayer
	local ok, controls = pcall(function()
		local ps = player:WaitForChild("PlayerScripts")
		return (require(ps:WaitForChild("PlayerModule") :: ModuleScript) :: any):GetControls()
	end)
	return if ok then controls else nil
end

local function selectKeys(keys: { Key }, duration: number, s: CinematicSettings.Settings): { Key }
	if s.reducedMotion and #keys > 2 then
		return { keys[1], keys[math.ceil(#keys / 2)], keys[#keys] }
	end
	if s.shortened and duration > 4 then
		local out = {}
		for _, k in keys do
			if k.t <= duration * 0.3 or k.t >= duration * 0.7 then
				table.insert(out, k)
			end
		end
		return out
	end
	return keys
end

local function makeSkipButton(onSkip: () -> ()): ScreenGui
	local gui = Instance.new("ScreenGui")
	gui.Name = "SFA_CinematicUI"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = 50
	local fade = Instance.new("Frame")
	fade.Name = "Fade"
	fade.Size = UDim2.fromScale(1, 1)
	fade.BackgroundColor3 = Color3.new(1, 1, 1)
	fade.BackgroundTransparency = 1
	fade.BorderSizePixel = 0
	fade.Parent = gui
	local btn = Instance.new("TextButton")
	btn.Name = "Skip"
	btn.AnchorPoint = Vector2.new(1, 1)
	btn.Position = UDim2.new(1, -24, 1, -24)
	btn.Size = UDim2.fromOffset(140, 44)
	btn.BackgroundColor3 = Color3.fromRGB(30, 34, 42)
	btn.BackgroundTransparency = 0.2
	btn.TextColor3 = Color3.new(1, 1, 1)
	btn.Font = Enum.Font.GothamBold
	btn.TextSize = 18
	btn.Text = "Skip  [Space]"
	btn.Selectable = true
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 10)
	corner.Parent = btn
	btn.Activated:Connect(onSkip)
	btn.Parent = gui
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	return gui
end

-- Plays cinematic `id`. onEvent receives timeline events (e.g. gate_state, door_open) so world scripts can react.
-- Yields until finished or skipped; returns true if it ran to the end, false if skipped / not played.
function CinematicPlayer.play(id: string, onEvent: EventHandler?): boolean
	local data = Cinematics[id]
	if not data or playing then
		return false
	end
	local s = CinematicSettings.get()
	if s.skipAll then
		if onEvent then
			for _, ev in data.events do
				onEvent(ev, s) -- world state still has to reach its end state
			end
		end
		return false
	end
	playing = true
	local camera = Workspace.CurrentCamera
	local prevType, prevFov, prevSubject = camera.CameraType, camera.FieldOfView, camera.CameraSubject
	local controls = getControls()
	if controls then
		controls:Disable()
	end
	local skipped = false
	local finished = Instance.new("BindableEvent")
	local connections: { RBXScriptConnection } = {}
	local tweens: { Tween } = {}
	local gui: ScreenGui

	local function restore()
		for _, t in tweens do
			t:Cancel()
		end
		for _, c in connections do
			c:Disconnect()
		end
		ContextActionService:UnbindAction(SKIP_ACTION)
		camera.CameraType = prevType == Enum.CameraType.Scriptable and Enum.CameraType.Custom or prevType
		camera.FieldOfView = prevFov
		camera.CameraSubject = prevSubject
		if controls then
			controls:Enable()
		end
		if gui then
			gui:Destroy()
		end
		playing = false
	end

	local function skip()
		if not skipped then
			skipped = true
			finished:Fire()
		end
	end
	gui = makeSkipButton(skip)
	ContextActionService:BindActionAtPriority(SKIP_ACTION, function(_, state)
		if state == Enum.UserInputState.Begin then
			skip()
		end
		return Enum.ContextActionResult.Sink
	end, false, Enum.ContextActionPriority.High.Value, Enum.KeyCode.Space, Enum.KeyCode.ButtonB)
	local char = Players.LocalPlayer.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if hum then
		table.insert(connections, hum.Died:Connect(skip))
	end

	local keys = selectKeys(data.keys :: { Key }, data.duration_s, s)
	camera.CameraType = Enum.CameraType.Scriptable
	camera.CFrame = Coords.lookAt(keys[1].position, keys[1].look_at)
	camera.FieldOfView = Coords.lensToFov(keys[1].fov_hint_mm)

	-- timeline events
	local fired: { [number]: boolean } = {}
	local t0 = os.clock()
	local timeScale = 1
	if s.shortened and data.duration_s > 4 then
		timeScale = 0.6 -- roughly the share of time kept
	end
	table.insert(connections, game:GetService("RunService").RenderStepped:Connect(function()
		local t = (os.clock() - t0) / timeScale
		for i, ev in data.events do
			if not fired[i] and t >= (ev.t or 0) then
				fired[i] = true
				if onEvent then
					task.spawn(onEvent, ev, s)
				end
			end
		end
	end))

	task.spawn(function()
		local ok, err = pcall(function()
			for i = 2, #keys do
				if skipped then
					return
				end
				local a, b = keys[i - 1], keys[i]
				local dt = math.max(0.05, b.t - a.t)
				if s.reducedMotion then
					-- hold, then cut (with a short fade if flashing is allowed to be soft)
					task.wait(math.min(dt, 2.5))
					camera.CFrame = Coords.lookAt(b.position, b.look_at)
					camera.FieldOfView = Coords.lensToFov(b.fov_hint_mm)
				else
					local info = TweenInfo.new(dt, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
					local tw = TweenService:Create(camera, info, {
						CFrame = Coords.lookAt(b.position, b.look_at),
						FieldOfView = Coords.lensToFov(b.fov_hint_mm),
					})
					table.insert(tweens, tw)
					tw:Play()
					tw.Completed:Wait()
				end
			end
		end)
		if not ok then
			warn("[CinematicPlayer] " .. tostring(err))
		end
		if not skipped then
			finished:Fire()
		end
	end)

	finished.Event:Wait()
	if skipped and onEvent then
		-- deliver remaining events so the world ends in the correct state
		for i, ev in data.events do
			if not fired[i] then
				onEvent(ev, s)
			end
		end
	end
	restore()
	finished:Destroy()
	return not skipped
end

function CinematicPlayer.isPlaying(): boolean
	return playing
end

return CinematicPlayer
