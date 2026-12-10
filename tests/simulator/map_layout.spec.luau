--!strict
-- Simulator Phase 1 map blockout checks. Run from the repo root:  lune run tests/simulator/map_layout.spec
-- Pure-data checks on MapLayout; covers the geometric half of the Phase 1 testing requirements.
-- (Walking around and the in-game view still need a Studio playtest: see documentation/SIM_PHASE1_MAP.md.)

local MapConfig = require("../../src/simulator/shared/Config/MapConfig")
local MapLayout = require("../../src/simulator/shared/Map/MapLayout")

local failures, passes = 0, 0
local function check(cond: boolean, msg: string)
	if cond then
		passes += 1
	else
		failures += 1
		print("FAIL: " .. msg)
	end
end
local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

type Box = { x0: number, x1: number, y0: number, y1: number, z0: number, z1: number }
local function aabb(p: any): Box
	return {
		x0 = p.position.x - p.size.x / 2,
		x1 = p.position.x + p.size.x / 2,
		y0 = p.position.y - p.size.y / 2,
		y1 = p.position.y + p.size.y / 2,
		z0 = p.position.z - p.size.z / 2,
		z1 = p.position.z + p.size.z / 2,
	}
end
local function overlapVolume(a: Box, b: Box): number
	local dx = math.min(a.x1, b.x1) - math.max(a.x0, b.x0)
	local dy = math.min(a.y1, b.y1) - math.max(a.y0, b.y0)
	local dz = math.min(a.z1, b.z1) - math.max(a.z0, b.z0)
	if dx <= 1e-6 or dy <= 1e-6 or dz <= 1e-6 then
		return 0
	end
	return dx * dy * dz
end

local function deepCopy(t: any): any
	if type(t) ~= "table" then
		return t
	end
	local c = {}
	for k, v in t do
		c[k] = deepCopy(v)
	end
	return c
end

local L = MapLayout.compute(MapConfig)
local function find(path: string, name: string): any
	for _, p in L.parts do
		if p.path == path and p.name == name then
			return p
		end
	end
	error("missing part " .. path .. "/" .. name)
end

local S = MapConfig.SurfaceY
local F = MapConfig.CanyonFloorY
local court = aabb(find("Courtyard", "CourtyardFloor"))
local deck = aabb(find("SnipingPlatform", "PlatformDeck"))

-- 1. Six player plots, correctly positioned ------------------------------------------------------------------
check(#L.plots == 6, "6 plots")
local rows: { [number]: number } = {}
for i, pl in L.plots do
	rows[pl.row] = (rows[pl.row] or 0) + 1
	local pad = aabb(find("Courtyard/Plots/Plot_" .. string.format("%02d", i), "Pad"))
	check(near(pad.x1 - pad.x0, 90) and near(pad.z1 - pad.z0, 110), "plot " .. i .. " is 90 x 110")
	check(pad.x0 >= court.x0 and pad.x1 <= court.x1 and pad.z0 >= court.z0 and pad.z1 <= court.z1, "plot " .. i .. " inside courtyard")
	check(near(pad.y0, S), "plot " .. i .. " sits on the courtyard surface")
	local sp = find("Courtyard/Plots/Plot_" .. string.format("%02d", i), "Spawn")
	local s = aabb(sp)
	check(sp.className == "SpawnLocation", "plot " .. i .. " has a SpawnLocation")
	check(s.x0 >= pad.x0 and s.x1 <= pad.x1 and s.z0 >= pad.z0 and s.z1 <= pad.z1 and near(s.y0, pad.y1), "spawn " .. i .. " stands on its plot")
	for j = i + 1, #L.plots do
		local other = aabb(find("Courtyard/Plots/Plot_" .. string.format("%02d", j), "Pad"))
		check(overlapVolume(pad, other) == 0, "plots " .. i .. " and " .. j .. " do not overlap")
	end
end
check(rows[1] == 3 and rows[2] == 3, "two rows of three")
check(near(court.x1 - court.x0, 360) and near(court.z1 - court.z0, 280), "courtyard is 360 x 280")

-- 2. Free movement: every pad (plots and facilities) keeps a walkway of at least 10 studs to every other pad and to
--    the courtyard edges, and pads are a low step.
local MIN_WALKWAY = 10
local pads = {}
for _, p in L.parts do
	if p.name == "Pad" then
		table.insert(pads, p)
	end
end
check(#pads == 10, "10 pads (6 plots + 4 facilities)")
for i, p in pads do
	local a = aabb(p)
	check(a.x0 - court.x0 >= MIN_WALKWAY and court.x1 - a.x1 >= MIN_WALKWAY - 1e-6, p.path .. " leaves side walkways")
	check(a.z0 - court.z0 >= MIN_WALKWAY - 1e-6 and court.z1 - a.z1 >= MIN_WALKWAY - 1e-6, p.path .. " leaves front/back walkways")
	check(a.y1 - S <= 1, p.path .. " is a walkable step")
	for j = i + 1, #pads do
		local b = aabb(pads[j])
		local sepX = math.max(b.x0 - a.x1, a.x0 - b.x1)
		local sepZ = math.max(b.z0 - a.z1, a.z0 - b.z1)
		check(math.max(sepX, sepZ) >= MIN_WALKWAY - 1e-6, "walkway between " .. p.path .. " and " .. pads[j].path)
	end
end

-- Blueprint arrangement: facilities in front (nearest the platform), plots 04-06 next, plots 01-03 at the back.
local facZ = aabb(find("Courtyard/Facilities/Shop", "Pad")).z0
local row2Z = aabb(find("Courtyard/Plots/Plot_04", "Pad")).z0
local row1Z = aabb(find("Courtyard/Plots/Plot_01", "Pad")).z0
check(facZ < row2Z and row2Z < row1Z, "facility row, then plots 04-06, then plots 01-03 going back from the platform")
check(aabb(find("Courtyard/Plots/Plot_01", "Pad")).x0 < aabb(find("Courtyard/Plots/Plot_03", "Pad")).x0, "plot 01 is on the left")

-- 3. The sniping platform is reachable: same surface height, flush with the courtyard ---------------------------
check(near(deck.x1 - deck.x0, 360) and near(deck.z1 - deck.z0, 40), "platform is 360 x 40")
check(near(deck.y1, S) and near(court.y1, S), "platform and courtyard share one surface height")
check(near(deck.z1, court.z0) and near(deck.x0, court.x0) and near(deck.x1, court.x1), "platform is flush with the courtyard")
for _, p in L.parts do
	local b = aabb(p)
	if p.canCollide and b.y0 >= S - 1e-6 and b.z0 < deck.z1 and b.z1 > deck.z0 and p.path ~= "Boundaries" then
		check(p.name == "EdgeRail" or p.name == "ViewBarrier", "only the edge rail and barrier stand on the platform (found " .. p.name .. ")")
		check(b.z1 <= deck.z0 + 1 + 1e-6, p.name .. " stays on the canyon edge of the platform")
	end
end

-- 4. Eleven hunting zones, consecutive and aligned -----------------------------------------------------------------
local active = {}
for _, z in L.zones do
	if z.status == "active" then
		table.insert(active, z)
	end
end
check(#active == 11, "11 active zones")
check(#L.zones - #active == 7, "7 reserved zones")
for i, z in active do
	check(near(z.zMax, -(i - 1) * 400) and near(z.zMax - z.zMin, 400), "zone " .. i .. " is the next 400-stud slice")
	local fl = aabb(find("Canyon/Zones/Zone_" .. string.format("%02d", i), "Floor"))
	check(near(fl.x1 - fl.x0, 300) and near(fl.z1 - fl.z0, 400), "zone " .. i .. " floor is 300 x 400")
	check(near(fl.x0, -150) and near(fl.x1, 150), "zone " .. i .. " floor is centred on the canyon")
end

-- 5. Canyon floor and sidewalls ---------------------------------------------------------------------------------------
local floorMinZ, floorMaxZ = math.huge, -math.huge
for i = 1, #active do
	local path = "Canyon/Zones/Zone_" .. string.format("%02d", i)
	local fl = aabb(find(path, "Floor"))
	floorMinZ, floorMaxZ = math.min(floorMinZ, fl.z0), math.max(floorMaxZ, fl.z1)
	check(near(fl.y1, F), "zone " .. i .. " floor top is the canyon floor height")
	local wl, wr = aabb(find(path, "WallLeft")), aabb(find(path, "WallRight"))
	check(near(wl.x1, -150) and near(wr.x0, 150), "zone " .. i .. " walls bound a 300-stud canyon")
	check(near(wl.z0, fl.z0) and near(wl.z1, fl.z1) and near(wr.z0, fl.z0) and near(wr.z1, fl.z1), "zone " .. i .. " walls span the zone")
	check(near(wl.y1 - F, 80) and near(wr.y1 - F, 80), "zone " .. i .. " walls are 80 studs tall from the canyon floor")
end
check(near(floorMaxZ - floorMinZ, 4400), "canyon is 4,400 studs long")
check(near(S - F, 40), "40-stud drop from platform to canyon floor")
local cap = aabb(find("Canyon", "EndCap"))
check(near(cap.z1, -4400), "end cap closes the canyon after zone 11")

-- 6. Clear view: nothing visible or solid rises off the canyon floor between the walls --------------------------
local view: Box = { x0 = -150, x1 = 150, y0 = F + 0.5, y1 = 200, z0 = -4400, z1 = 0 }
for _, p in L.parts do
	if p.transparency < 1 and p.role ~= "reserved" then
		check(overlapVolume(aabb(p), view) == 0, p.path .. "/" .. p.name .. " stays out of the line of sight")
	end
end
local rail = aabb(find("SnipingPlatform", "EdgeRail"))
check(rail.y1 - S <= 3, "edge rail is at most 3 studs tall, below eye level")
check(find("SnipingPlatform", "ViewBarrier").transparency == 1, "view barrier is invisible")

-- 7. Future zones can be added without moving anything -----------------------------------------------------------
local cfg2 = deepCopy(MapConfig)
cfg2.Zones[12].status = "active"
local L2 = MapLayout.compute(cfg2)
local index2: { [string]: any } = {}
for _, p in L2.parts do
	index2[p.path .. "/" .. p.name] = p
end
for _, p in L.parts do
	local key = p.path .. "/" .. p.name
	local q = index2[key]
	-- Expected changes: the end cap moves, zone 12 stops being reserved, and the next reserved footprint is trimmed
	-- behind the new end cap.
	if p.name ~= "EndCap" and p.path ~= "ReservedZones/Reserved_12" and p.path ~= "ReservedZones/Reserved_13" then
		check(q ~= nil and near(q.position.x, p.position.x) and near(q.position.y, p.position.y) and near(q.position.z, p.position.z)
			and near(q.size.x, p.size.x) and near(q.size.y, p.size.y) and near(q.size.z, p.size.z), "activating zone 12 leaves " .. key .. " untouched")
	end
end
check(index2["Canyon/Zones/Zone_12/Floor"] ~= nil, "zone 12 builds when activated")
check(near(aabb(index2["Canyon/EndCap"]).z1, -4800), "end cap moves to the end of zone 12")

-- 8. Organisation, anchoring and overlaps --------------------------------------------------------------------------
local containerSet: { [string]: boolean } = {}
for _, c in L.containers do
	containerSet[c.path] = true
end
local names: { [string]: boolean } = {}
for _, p in L.parts do
	check(containerSet[p.path] == true, p.name .. " lives in a named container (" .. p.path .. ")")
	local key = p.path .. "/" .. p.name
	check(not names[key], "unique name " .. key)
	names[key] = true
end
local solids = {}
for _, p in L.parts do
	if p.canCollide then
		table.insert(solids, p)
	end
end
for i = 1, #solids do
	for j = i + 1, #solids do
		local v = overlapVolume(aabb(solids[i]), aabb(solids[j]))
		check(v == 0, "no overlap: " .. solids[i].path .. "/" .. solids[i].name .. " vs " .. solids[j].path .. "/" .. solids[j].name)
	end
end

-- World boundaries enclose everything --------------------------------------------------------------------------------
for _, p in L.parts do
	local b = aabb(p)
	check(b.x0 >= L.bounds.xMin - 1e-6 and b.x1 <= L.bounds.xMax + 1e-6 and b.z0 >= L.bounds.zMin - 1e-6 and b.z1 <= L.bounds.zMax + 1e-6,
		p.name .. " is inside the world boundaries")
end
local leftMin = math.huge
for _, p in L.parts do
	if string.match(p.name, "^BoundaryLeft_") then
		leftMin = math.min(leftMin, aabb(p).z0)
	end
end
check(near(leftMin, -18 * 400 - MapConfig.Boundaries.Thickness), "boundaries already cover all 18 zones")
check(near(L.zones[#L.zones].zMin, -7200) and near(L.zones[12].zMax, -4400), "2,800 studs reserved after the 4,400 built")

-- Roblox size limit -----------------------------------------------------------------------------------------------------
for _, p in L.parts do
	check(p.size.x <= 2048 and p.size.y <= 2048 and p.size.z <= 2048, p.path .. "/" .. p.name .. " is within 2048 studs on every axis")
end

-- 4 facility placeholders ----------------------------------------------------------------------------------------------
local fac = 0
for _, c in L.containers do
	if string.match(c.path, "^Courtyard/Facilities/") then
		fac += 1
	end
end
check(fac == 4, "4 facility placeholders")

print(string.format("%d checks passed, %d failed", passes, failures))
if failures > 0 then
	error("map layout checks failed")
end
