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

-- Courtyard stack, platform edge to back: facility row, plots 04-06, plots 01-03 (as in the map blueprint).
-- The leftover depth is shared out as equal walkways between the rows and the courtyard edges.
MapConfig.Plots = {
	Count = 6,
	Columns = 3, -- per row, across X
	Rows = 2, -- row 1 (plots 01-03) is at the back of the courtyard, row 2 (04-06) nearer the platform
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
	WallTopY = 80, -- 80 studs above the canyon floor (40 above the walking surface)
	EndCapThickness = 30, -- wall closing the canyon after the last active zone
	-- Sidewall thickness is derived: (Courtyard.Width - Canyon.Width) / 2, so the walls line up with the plateau.
}

-- Facility placeholders: one row across the front of the courtyard, between the plots and the platform.
MapConfig.Facilities = {
	Count = 4,
	Width = 75, -- X
	Depth = 20, -- Z
	PadHeight = 0.5,
	Slots = {
		{ id = "Shop", label = "SHOP" },
		{ id = "Index", label = "AI INDEX" },
		{ id = "Rewards", label = "REWARDS" },
		{ id = "Events", label = "EVENTS" },
	},
}

MapConfig.Boundaries = {
	Thickness = 4,
	TopY = 200,
}

-- Roblox clamps Part and MeshPart sizes to 2048 studs per axis; longer pieces are split into equal segments.
MapConfig.MaxPartSize = 2048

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
