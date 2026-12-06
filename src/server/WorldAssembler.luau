--!strict
-- Assembles a world from manifest data around the meshes imported from assets/exports/worlds/<World>/*.fbx.
--   * Markers  -> Workspace.<World>.Markers : invisible, anchored, non-colliding Parts tagged "SFA_Marker"
--                 and "SFA_Marker_<TYPE>", with zone/props stored as attributes.
--   * Backdrops-> the cloud sea / abyss planes exceed the 2048-stud MeshPart limit, so they are rebuilt here
--                 from tiled Parts instead of being imported.
--   * HQ plots -> if ServerStorage.SFA_Templates.HQ_Template_A exists (imported manually), clone it onto plots 2-8.
-- No gameplay logic lives here.
local CollectionService = game:GetService("CollectionService")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Coords = require(Shared.Coords)
local Generated = Shared.Generated

local WorldAssembler = {}

type Marker = { name: string, type: string, zone: string, position: { number }, yaw_deg: number, size: { number }?, props: { [string]: any }? }

local BACKDROPS = {
	NexusPrime = { y = -180, size = 9000, color = Color3.fromRGB(205, 222, 240), material = Enum.Material.SmoothPlastic, transparency = 0.15 },
	ForgottenNetwork = { y = -120, size = 6000, color = Color3.fromRGB(22, 20, 26), material = Enum.Material.Slate, transparency = 0 },
}
local BACKDROP_CENTER_Z = { NexusPrime = 0, ForgottenNetwork = -400 } -- Blender y=400 -> Roblox z=-400

local function worldFolder(world: string): Folder
	local f = Workspace:FindFirstChild(world)
	if not f then
		local nf = Instance.new("Folder")
		nf.Name = world
		nf.Parent = Workspace
		return nf
	end
	return f :: Folder
end

local function setAttr(inst: Instance, key: string, v: any)
	local t = typeof(v)
	if t == "string" or t == "number" or t == "boolean" then
		inst:SetAttribute(key, v)
	elseif t == "table" then
		local arr = v :: { any }
		if #arr == 3 and typeof(arr[1]) == "number" then
			inst:SetAttribute(key, Vector3.new(arr[1], arr[2], arr[3]))
		elseif #arr == 2 and typeof(arr[1]) == "number" then
			inst:SetAttribute(key, Vector2.new(arr[1], arr[2]))
		else
			local parts = {}
			for _, x in arr do
				table.insert(parts, tostring(x))
			end
			inst:SetAttribute(key, table.concat(parts, ","))
		end
	end
end

function WorldAssembler.buildMarkers(world: string): Folder
	local markers = require(Generated:FindFirstChild("Markers_" .. world) :: ModuleScript) :: { Marker }
	local root = worldFolder(world)
	local old = root:FindFirstChild("Markers")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "Markers"
	for _, m in markers do
		local p = Instance.new("Part")
		p.Name = m.name
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = m.type == "BOUNDARY" or m.type == "CHECKPOINT"
		p.Transparency = 1
		p.Size = if m.size then Coords.vec(m.size) else Vector3.new(2, 2, 2)
		p.CFrame = CFrame.new(Coords.vec(m.position)) * CFrame.Angles(0, math.rad(m.yaw_deg), 0)
		p:SetAttribute("MarkerType", m.type)
		p:SetAttribute("Zone", m.zone)
		if m.props then
			for k, v in m.props do
				setAttr(p, k, v)
			end
		end
		CollectionService:AddTag(p, "SFA_Marker")
		CollectionService:AddTag(p, "SFA_Marker_" .. m.type)
		p.Parent = folder
	end
	folder.Parent = root
	return folder
end

function WorldAssembler.buildBackdrop(world: string)
	local b = BACKDROPS[world]
	if not b then
		return
	end
	local root = worldFolder(world)
	if root:FindFirstChild("Backdrop") then
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = "Backdrop"
	local tile = 2000
	local n = math.ceil(b.size / tile)
	local half = (n * tile) / 2
	for i = 0, n - 1 do
		for j = 0, n - 1 do
			local p = Instance.new("Part")
			p.Name = "Backdrop_" .. i .. "_" .. j
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.CastShadow = false
			p.Material = b.material
			p.Color = b.color
			p.Transparency = b.transparency
			p.Size = Vector3.new(tile, 1, tile)
			p.Position = Vector3.new(-half + tile * (i + 0.5), b.y, BACKDROP_CENTER_Z[world] - half + tile * (j + 0.5))
			p.Parent = folder
		end
	end
	folder.Parent = root
	if world == "NexusPrime" then
		local clouds = Workspace.Terrain:FindFirstChildOfClass("Clouds") or Instance.new("Clouds")
		clouds.Cover = 0.55
		clouds.Density = 0.6
		clouds.Parent = Workspace.Terrain
	end
end

-- Clone HQ_Template_A (authored on plot 1) onto every other plot. Requires the template to be imported manually
-- into ServerStorage.SFA_Templates with its PrimaryPart/pivot at the plot-1 origin.
function WorldAssembler.placeHQTemplates(): number
	local templates = ServerStorage:FindFirstChild("SFA_Templates")
	local tpl = templates and templates:FindFirstChild("HQ_Template_A")
	if not (tpl and tpl:IsA("Model")) then
		warn("[WorldAssembler] ServerStorage.SFA_Templates.HQ_Template_A not found; HQ plots 2-8 left as pads")
		return 0
	end
	local placement = require(Generated.HQPlacement) :: any
	local authored = CFrame.new(Coords.vec(placement.template_authored_at))
	local plot1Yaw = placement.plots[1].yaw_deg
	local root = worldFolder("NexusPrime")
	local hq = root:FindFirstChild("HQPlots") or Instance.new("Folder")
	hq.Name = "HQPlots"
	hq.Parent = root
	local placed = 0
	for _, plot in placement.plots do
		if not plot.detailed_in_blend and not hq:FindFirstChild("HQ_Plot" .. plot.plot) then
			local clone = (tpl :: Model):Clone()
			clone.Name = "HQ_Plot" .. plot.plot
			local yawDelta = math.rad(plot.yaw_deg - plot1Yaw)
			local relative = authored:Inverse() * clone:GetPivot()
			clone:PivotTo(CFrame.new(Coords.vec(plot.origin)) * CFrame.Angles(0, yawDelta, 0) * relative)
			clone.Parent = hq
			placed += 1
		end
	end
	return placed
end

function WorldAssembler.assemble(world: string)
	WorldAssembler.buildMarkers(world)
	WorldAssembler.buildBackdrop(world)
	if world == "NexusPrime" then
		WorldAssembler.placeHQTemplates()
	end
end

return WorldAssembler
