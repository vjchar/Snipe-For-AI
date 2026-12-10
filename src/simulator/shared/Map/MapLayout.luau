--!strict
-- Pure layout math for the simulator map blockout. No Instances and no Roblox services: MapLayout.compute
-- turns a MapConfig table into plain data (containers + part specs) that MapBuilder turns into Parts.
-- Keeping this pure lets the layout be unit-tested outside Studio (tests/simulator, run with Lune).

local MapLayout = {}

export type Vec3 = { x: number, y: number, z: number }
export type Label = { text: string, face: string }
export type PartSpec = {
	path: string, -- container path under the map root, e.g. "Canyon/Zones/Zone_01"
	name: string,
	className: string, -- "Part" or "SpawnLocation"
	size: Vec3,
	position: Vec3, -- centre
	color: { number },
	material: string,
	transparency: number,
	canCollide: boolean,
	canQuery: boolean,
	canTouch: boolean,
	castShadow: boolean,
	role: string, -- structural | marker | label | spawn | barrier | reserved
	label: Label?,
	attributes: { [string]: any },
}
export type Container = { path: string, className: string, attributes: { [string]: any } }
export type ZoneInfo = { index: number, id: string, name: string, status: string, release: string, zMin: number, zMax: number }
export type PlotInfo = { index: number, row: number, column: number, xMin: number, xMax: number, zMin: number, zMax: number }
export type Layout = {
	rootName: string,
	containers: { Container },
	parts: { PartSpec },
	zones: { ZoneInfo },
	plots: { PlotInfo },
	bounds: { xMin: number, xMax: number, zMin: number, zMax: number },
}

local function v(x: number, y: number, z: number): Vec3
	return { x = x, y = y, z = z }
end

-- Builds a part spec from an axis-aligned box given by its min/max corners.
local function box(
	path: string,
	name: string,
	xMin: number,
	xMax: number,
	yMin: number,
	yMax: number,
	zMin: number,
	zMax: number,
	opts: { [string]: any }
): PartSpec
	assert(xMax > xMin and yMax > yMin and zMax > zMin, "degenerate box " .. name)
	return {
		path = path,
		name = name,
		className = opts.className or "Part",
		size = v(xMax - xMin, yMax - yMin, zMax - zMin),
		position = v((xMin + xMax) / 2, (yMin + yMax) / 2, (zMin + zMax) / 2),
		color = opts.color,
		material = opts.material,
		transparency = opts.transparency or 0,
		canCollide = if opts.canCollide == nil then true else opts.canCollide,
		canQuery = if opts.canQuery == nil then true else opts.canQuery,
		canTouch = if opts.canTouch == nil then true else opts.canTouch,
		castShadow = if opts.castShadow == nil then true else opts.castShadow,
		role = opts.role or "structural",
		label = opts.label,
		attributes = opts.attributes or {},
	}
end

local function pad2(n: number): string
	return string.format("%02d", n)
end

function MapLayout.compute(cfg: any): Layout
	local parts: { PartSpec } = {}
	local containers: { Container } = {}
	local zones: { ZoneInfo } = {}
	local plots: { PlotInfo } = {}

	local function container(path: string, className: string?, attributes: { [string]: any }?)
		table.insert(containers, { path = path, className = className or "Folder", attributes = attributes or {} })
	end
	local function add(p: PartSpec)
		table.insert(parts, p)
	end

	local pal = cfg.Palette
	local mat = cfg.Materials
	local surfaceY: number = cfg.SurfaceY
	local floorY: number = cfg.CanyonFloorY
	local bottomY: number = cfg.FoundationBottomY

	local courtW: number = cfg.Courtyard.Width
	local courtD: number = cfg.Courtyard.Depth
	local platW: number = cfg.SnipingPlatform.Width
	local platD: number = cfg.SnipingPlatform.Depth
	local canyonW: number = cfg.Canyon.Width
	local zoneLen: number = cfg.ZoneLength
	local wallT = (courtW - canyonW) / 2
	assert(platW == courtW, "SnipingPlatform.Width must equal Courtyard.Width (one continuous surface)")
	assert(wallT >= 1, "Courtyard must be wider than the canyon so sidewalls fit")
	assert(cfg.Canyon.WallTopY > surfaceY, "Canyon walls must rise above the walking surface")

	local halfW = courtW / 2
	local halfC = canyonW / 2
	-- Z bands, front (canyon) to back.
	local platZ0, platZ1 = 0, platD
	local courtZ0, courtZ1 = platZ1, platZ1 + courtD

	container("Courtyard")
	container("Courtyard/Facilities")
	container("Courtyard/Plots")
	container("SnipingPlatform")
	container("Canyon")
	container("Canyon/Zones")
	container("ReservedZones")
	container("Boundaries")

	-- Sniping platform -------------------------------------------------------------------------------------
	add(box("SnipingPlatform", "PlatformDeck", -halfW, halfW, bottomY, surfaceY, platZ0, platZ1, {
		color = pal.Platform,
		material = mat.Ground,
		label = { text = "SNIPING PLATFORM", face = "Top" },
	}))
	local rail = cfg.SnipingPlatform.Rail
	add(box("SnipingPlatform", "EdgeRail", -halfW, halfW, surfaceY, surfaceY + rail.Height, platZ0, platZ0 + rail.Thickness, {
		color = pal.Rail,
		material = mat.Ground,
	}))
	add(box("SnipingPlatform", "ViewBarrier", -halfW, halfW, surfaceY + rail.Height, cfg.SnipingPlatform.ViewBarrierTop, platZ0, platZ0 + rail.Thickness, {
		color = pal.Boundary,
		material = mat.Marker,
		transparency = 1,
		castShadow = false,
		canQuery = false,
		role = "barrier",
	}))

	-- Courtyard + plots ----------------------------------------------------------------------------------------
	add(box("Courtyard", "CourtyardFloor", -halfW, halfW, bottomY, surfaceY, courtZ0, courtZ1, {
		color = pal.Ground,
		material = mat.Ground,
	}))
	local pc = cfg.Plots
	local fc = cfg.Facilities
	assert(pc.Columns * pc.Rows == pc.Count, "Plots.Columns * Plots.Rows must equal Plots.Count")
	assert(#fc.Slots == fc.Count, "Facilities.Slots must list Facilities.Count entries")
	-- Courtyard stack from the platform edge: facility row, then plot rows from the front (row = Rows) to the back
	-- (row 1). Equal walkways between every band and at both courtyard edges.
	local gapZ = (courtD - fc.Depth - pc.Rows * pc.Depth) / (pc.Rows + 2)
	local gapX = (courtW - pc.Columns * pc.Width) / (pc.Columns + 1)
	local fGapX = (courtW - fc.Count * fc.Width) / (fc.Count + 1)
	assert(gapX > 0 and gapZ > 0 and fGapX > 0, "Plots and facilities do not fit in the courtyard")

	local fz0 = courtZ0 + gapZ
	for i, slot in fc.Slots do
		local x0 = -halfW + fGapX + (i - 1) * (fc.Width + fGapX)
		local path = "Courtyard/Facilities/" .. slot.id
		container(path, "Model", { FacilityId = slot.id })
		add(box(path, "Pad", x0, x0 + fc.Width, surfaceY, surfaceY + fc.PadHeight, fz0, fz0 + fc.Depth, {
			color = pal.Facility,
			material = mat.Ground,
			label = { text = slot.label, face = "Top" },
			attributes = { FacilityId = slot.id },
		}))
	end

	for row = 1, pc.Rows do
		local bandFromFront = pc.Rows - row -- 0 for the front row
		local z0 = fz0 + fc.Depth + gapZ + bandFromFront * (pc.Depth + gapZ)
		for col = 1, pc.Columns do
			local index = (row - 1) * pc.Columns + col
			local x0 = -halfW + gapX + (col - 1) * (pc.Width + gapX)
			local x1, z1 = x0 + pc.Width, z0 + pc.Depth
			local path = "Courtyard/Plots/Plot_" .. pad2(index)
			container(path, "Model", { PlotId = index, Row = row, Column = col })
			table.insert(plots, { index = index, row = row, column = col, xMin = x0, xMax = x1, zMin = z0, zMax = z1 })
			add(box(path, "Pad", x0, x1, surfaceY, surfaceY + pc.PadHeight, z0, z1, {
				color = pal.Plot,
				material = mat.Ground,
				label = { text = "PLOT " .. pad2(index), face = "Top" },
				attributes = { PlotId = index },
			}))
			local s = pc.Spawn
			local cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
			local sy = surfaceY + pc.PadHeight
			add(box(path, "Spawn", cx - s.Width / 2, cx + s.Width / 2, sy, sy + s.Height, cz - s.Depth / 2, cz + s.Depth / 2, {
				className = "SpawnLocation",
				color = pal.Spawn,
				material = mat.Ground,
				role = "spawn",
				attributes = { PlotId = index },
			}))
		end
	end

	-- Canyon zones -----------------------------------------------------------------------------------------------
	local sign = cfg.Sign
	assert(sign.Width <= wallT, "Sign.Width must fit on the sidewall top")
	local line = cfg.ZoneLine
	local wallTop: number = cfg.Canyon.WallTopY
	local activeCount = 0
	local seenReserved = false
	for i, z in cfg.Zones do
		local zMax = -(i - 1) * zoneLen
		local zMin = zMax - zoneLen
		table.insert(zones, { index = i, id = z.id, name = z.name, status = z.status, release = z.release, zMin = zMin, zMax = zMax })
		if z.status == "active" then
			assert(not seenReserved, "Active zones must be consecutive from the platform: " .. z.id .. " follows a reserved zone")
			activeCount += 1
			local path = "Canyon/Zones/Zone_" .. pad2(i)
			container(path, "Model", { ZoneId = z.id, ZoneIndex = i, ZoneName = z.name, Release = z.release })
			local attrs = { ZoneId = z.id, ZoneIndex = i }
			add(box(path, "Floor", -halfC, halfC, bottomY, floorY, zMin, zMax, {
				color = if i % 2 == 1 then pal.ZoneFloorA else pal.ZoneFloorB,
				material = mat.Ground,
				label = { text = string.format("ZONE %s\n%s", pad2(i), string.upper(z.name)), face = "Top" },
				attributes = attrs,
			}))
			add(box(path, "WallLeft", -halfW, -halfC, bottomY, wallTop, zMin, zMax, {
				color = pal.Wall,
				material = mat.Wall,
				attributes = attrs,
			}))
			add(box(path, "WallRight", halfC, halfW, bottomY, wallTop, zMin, zMax, {
				color = pal.Wall,
				material = mat.Wall,
				attributes = attrs,
			}))
			-- Painted start line and a sign on the left wall top, both facing the platform (+Z).
			add(box(path, "StartLine", -halfC, halfC, floorY, floorY + line.Height, zMax - line.Depth, zMax, {
				color = pal.ZoneLine,
				material = mat.Marker,
				canCollide = false,
				canQuery = false,
				canTouch = false,
				castShadow = false,
				role = "marker",
			}))
			local sx = -(halfC + halfW) / 2
			add(box(path, "Sign", sx - sign.Width / 2, sx + sign.Width / 2, wallTop, wallTop + sign.Height, zMax - sign.Thickness, zMax, {
				color = pal.Sign,
				material = mat.Marker,
				role = "label",
				label = { text = string.format("ZONE %s: %s", pad2(i), string.upper(z.name)), face = "Back" },
				attributes = attrs,
			}))
		else
			assert(z.status == "reserved", "Unknown zone status " .. tostring(z.status))
			seenReserved = true
		end
	end
	assert(activeCount >= 1, "At least one zone must be active")

	local canyonEnd = -activeCount * zoneLen
	local capT: number = cfg.Canyon.EndCapThickness
	add(box("Canyon", "EndCap", -halfW, halfW, bottomY, wallTop, canyonEnd - capT, canyonEnd, {
		color = pal.Wall,
		material = mat.Wall,
	}))

	-- Reserved footprints: ghost volumes only (no collision, no queries). The first one starts behind the end cap.
	for _, zi in zones do
		if zi.status == "reserved" then
			local zMax = if zi.zMax == canyonEnd then canyonEnd - capT else zi.zMax
			container("ReservedZones/Reserved_" .. pad2(zi.index), "Model", { ZoneId = zi.id, ZoneIndex = zi.index, Release = zi.release })
			add(box("ReservedZones/Reserved_" .. pad2(zi.index), "Footprint", -halfW, halfW, bottomY, floorY, zi.zMin, zMax, {
				color = pal.Reserved,
				material = mat.Marker,
				transparency = 0.85,
				canCollide = false,
				canQuery = false,
				canTouch = false,
				castShadow = false,
				role = "reserved",
				label = { text = string.format("RESERVED ZONE %s (%s)", pad2(zi.index), zi.release), face = "Top" },
				attributes = { ZoneId = zi.id, ZoneIndex = zi.index },
			}))
		end
	end

	-- World boundaries: invisible walls around the full footprint, reserved zones included, so adding zones
	-- never requires moving them. Long walls are split into equal segments under MaxPartSize.
	local bt: number = cfg.Boundaries.Thickness
	local bTop: number = cfg.Boundaries.TopY
	local farZ = -#cfg.Zones * zoneLen
	local backZ = courtZ1
	local maxSize: number = cfg.MaxPartSize
	local bopts = { color = pal.Boundary, material = mat.Marker, transparency = 1, castShadow = false, canQuery = false, role = "barrier" }
	local function segmentedZ(name: string, x0: number, x1: number, z0: number, z1: number)
		local n = math.ceil((z1 - z0) / maxSize)
		local step = (z1 - z0) / n
		for k = 1, n do
			add(box("Boundaries", string.format("%s_%02d", name, k), x0, x1, bottomY, bTop, z0 + (k - 1) * step, z0 + k * step, bopts))
		end
	end
	segmentedZ("BoundaryLeft", -halfW - bt, -halfW, farZ - bt, backZ + bt)
	segmentedZ("BoundaryRight", halfW, halfW + bt, farZ - bt, backZ + bt)
	add(box("Boundaries", "BoundaryBack", -halfW, halfW, bottomY, bTop, backZ, backZ + bt, bopts))
	add(box("Boundaries", "BoundaryFar", -halfW, halfW, bottomY, bTop, farZ - bt, farZ, bopts))

	for _, p in parts do
		assert(p.size.x <= maxSize and p.size.y <= maxSize and p.size.z <= maxSize, p.name .. " exceeds MaxPartSize")
	end

	return {
		rootName = cfg.RootName,
		containers = containers,
		parts = parts,
		zones = zones,
		plots = plots,
		bounds = { xMin = -halfW - bt, xMax = halfW + bt, zMin = farZ - bt, zMax = backZ + bt },
	}
end

return MapLayout
