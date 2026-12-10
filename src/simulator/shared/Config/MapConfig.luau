--!strict
-- Simulator map blockout configuration (Simulator Phase 1).
-- Every map dimension lives here. MapLayout derives all positions from these values, so the layout can be
-- adjusted (or zones added) by editing this file only. Units are studs. Roblox axes: +Y up, the canyon runs
-- toward -Z from the front edge of the sniping platform (Z = 0). Players on the platform face -Z; their left is -X.

local MapConfig = {}

MapConfig.RootName = "SimulatorMap"
-- The map is generated: the server rebuilds it from this config on start, replacing any baked copy.
MapConfig.RebuildOnServerStart = true

-- Heights. The courtyard, plots, facilities and sniping platform share one walking surface.
MapConfig.SurfaceY = 40 -- top of the courtyard / sniping platform
MapConfig.CanyonFloorY = 0 -- top of the canyon floor (SurfaceY - CanyonFloorY = 40-stud drop)
MapConfig.FoundationBottomY = -4 -- bottom of every ground slab

MapConfig.Courtyard = {
	Width = 360, -- X
	Depth = 280, -- Z
}

MapConfig.Plots = {
	Count = 6,
	Columns = 3, -- per row, across X
	Rows = 2, -- row 1 is nearest the sniping platform
	Width = 90, -- X
	Depth = 110, -- Z
	PadHeight = 0.5, -- plot pads sit on the courtyard surface
	Spawn = { Width = 8, Height = 1, Depth = 8 },
}

MapConfig.SnipingPlatform = {
	Width = 360, -- X, matches the courtyard so the two form one continuous walking surface
	Depth = 40, -- Z
	Rail = { Height = 3, Thickness = 1 }, -- visible low rail along the canyon edge
	-- Invisible wall above the rail: keeps players on the platform without blocking the view.
	ViewBarrierTop = 200,
}

MapConfig.Canyon = {
	Width = 300, -- X, the huntable floor between the sidewalls
	FloorThickness = 4,
	WallTopY = 60, -- 20 studs above the walking surface, so walls frame the view without blocking it
	EndCapThickness = 30, -- wall closing the canyon after the last active zone
	-- Sidewall thickness is derived: (Courtyard.Width - Canyon.Width) / 2, so the walls line up with the plateau.
}

MapConfig.Facilities = {
	StripDepth = 60, -- Z, service strip behind the courtyard
	Count = 4,
	Width = 75,
	Depth = 40,
	PadHeight = 0.5,
	Slots = {
		{ id = "Facility1", label = "FACILITY 1\n(future shop)" },
		{ id = "Facility2", label = "FACILITY 2\n(future shop)" },
		{ id = "Facility3", label = "FACILITY 3\n(future facility)" },
		{ id = "Facility4", label = "FACILITY 4\n(future facility)" },
	},
}

MapConfig.Boundaries = {
	Thickness = 4,
	TopY = 200,
}

-- Hunting zones in canyon order. Each zone is ZoneLength studs long and Canyon.Width wide.
-- status "active" builds the zone; "reserved" only marks its footprint for a future update.
-- To add a zone later: change its status to "active" (and name it). Nothing else moves.
MapConfig.ZoneLength = 400
MapConfig.Zones = {
	{ id = "Z01", name = "Scrapyard", status = "active", release = "V1.0" },
	{ id = "Z02", name = "Zone 02", status = "active", release = "V1.0" },
	{ id = "Z03", name = "Zone 03", status = "active", release = "V1.0" },
	{ id = "Z04", name = "Zone 04", status = "active", release = "V1.0" },
	{ id = "Z05", name = "Zone 05", status = "active", release = "V1.0" },
	{ id = "Z06", name = "Zone 06", status = "active", release = "V1.0" },
	{ id = "Z07", name = "Zone 07", status = "active", release = "V1.0" },
	{ id = "Z08", name = "Zone 08", status = "active", release = "V1.0" },
	{ id = "Z09", name = "Zone 09", status = "active", release = "V1.0" },
	{ id = "Z10", name = "Zone 10", status = "active", release = "V1.0" },
	{ id = "Z11", name = "Zone 11", status = "active", release = "V1.0" },
	{ id = "Z12", name = "Zone 12", status = "reserved", release = "V1.1" },
	{ id = "Z13", name = "Zone 13", status = "reserved", release = "V1.2" },
	{ id = "Z14", name = "Zone 14", status = "reserved", release = "V1.3" },
	{ id = "Z15", name = "Zone 15", status = "reserved", release = "V1.4" },
	{ id = "Z16", name = "Zone 16", status = "reserved", release = "V1.5" },
	{ id = "Z17", name = "Zone 17", status = "reserved", release = "V1.6" },
	{ id = "Z18", name = "Zone 18", status = "reserved", release = "V1.7" },
}

-- Neutral greybox palette (RGB 0-255) and basic materials.
MapConfig.Palette = {
	Ground = { 163, 162, 165 },
	Platform = { 175, 175, 178 },
	Plot = { 199, 199, 202 },
	Facility = { 185, 185, 188 },
	Spawn = { 210, 210, 212 },
	Wall = { 105, 104, 108 },
	ZoneFloorA = { 150, 150, 153 },
	ZoneFloorB = { 135, 135, 138 },
	ZoneLine = { 230, 230, 232 },
	Sign = { 90, 90, 94 },
	Rail = { 120, 120, 124 },
	Reserved = { 200, 200, 205 },
	Boundary = { 255, 255, 255 },
}
MapConfig.Materials = {
	Ground = "SmoothPlastic",
	Wall = "Concrete",
	Marker = "SmoothPlastic",
}

MapConfig.Sign = { Width = 26, Height = 12, Thickness = 1 } -- zone signs stand on the left wall top (must fit its width)
MapConfig.ZoneLine = { Depth = 2, Height = 0.2 } -- painted strip marking each zone start

return MapConfig
