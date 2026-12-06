--!strict
-- Player accessibility options for cinematics. Persisting them is a later-phase task (no DataStore in Phase 01);
-- they default from the platform's ReducedMotion preference where available.
local UserGameSettings = UserSettings():GetService("UserGameSettings")

export type Settings = {
	reducedMotion: boolean,   -- hard cuts between first / middle / last key, no shake, slower ring speeds
	reducedFlashing: boolean, -- flashes become 0.4 s fades, beacons fade instead of blink
	shortened: boolean,       -- play only the first and last 30 %
	skipAll: boolean,         -- never play cinematics
}

local reduced = false
pcall(function()
	reduced = (UserGameSettings :: any).ReducedMotion == true
end)

local current: Settings = {
	reducedMotion = reduced,
	reducedFlashing = reduced,
	shortened = false,
	skipAll = false,
}

local CinematicSettings = {}

function CinematicSettings.get(): Settings
	return table.clone(current)
end

function CinematicSettings.set(patch: { [string]: boolean })
	for k, v in patch do
		if (current :: any)[k] ~= nil and typeof(v) == "boolean" then
			(current :: any)[k] = v
		end
	end
end

return CinematicSettings
