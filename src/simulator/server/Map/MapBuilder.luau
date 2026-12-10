--!strict
-- Turns a MapLayout (plain data) into anchored greybox Parts under one root Folder.
-- `api` is optional and only exists so the same code can run under Lune (tests and the offline .rbxm export);
-- in Roblox it defaults to the engine globals.

local MapBuilder = {}

type Api = { Instance: any, Vector3: any, CFrame: any, Color3: any, UDim2: any, Font: any, Enum: any }

local function defaultApi(): Api
	return { Instance = Instance, Vector3 = Vector3, CFrame = CFrame, Color3 = Color3, UDim2 = UDim2, Font = Font, Enum = Enum }
end

-- Keeps SurfaceGui canvases small (mobile memory) while text stays legible.
local MAX_CANVAS = 1024

local function addLabel(api: Api, part: any, label: { text: string, face: string }, size: { x: number, y: number, z: number })
	local w, h
	if label.face == "Top" or label.face == "Bottom" then
		w, h = size.x, size.z
	elseif label.face == "Front" or label.face == "Back" then
		w, h = size.x, size.y
	else
		w, h = size.z, size.y
	end
	local gui = api.Instance.new("SurfaceGui")
	gui.Name = "Label"
	gui.Face = api.Enum.NormalId[label.face]
	gui.SizingMode = api.Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = math.min(20, MAX_CANVAS / math.max(w, h))
	gui.LightInfluence = 0
	local text = api.Instance.new("TextLabel")
	text.Name = "Text"
	text.BackgroundTransparency = 1
	text.Size = api.UDim2.fromScale(1, 1)
	text.Text = label.text
	text.TextScaled = true
	text.FontFace = api.Font.fromEnum(api.Enum.Font.GothamBold)
	text.TextColor3 = api.Color3.fromRGB(40, 40, 44)
	text.Parent = gui
	gui.Parent = part
end

function MapBuilder.build(layout: any, parent: any, api: Api?): any
	local a: Api = api or defaultApi()

	local root = a.Instance.new("Folder")
	root.Name = layout.rootName
	root:SetAttribute("Generated", true)

	local byPath: { [string]: any } = { [""] = root }
	for _, c in layout.containers do
		local parentPath, name = string.match(c.path, "^(.*)/([^/]+)$")
		if not parentPath then
			parentPath, name = "", c.path
		end
		local inst = a.Instance.new(c.className)
		inst.Name = name
		for k, v in c.attributes do
			inst:SetAttribute(k, v)
		end
		inst.Parent = assert(byPath[parentPath :: string], "container parent missing: " .. c.path)
		byPath[c.path] = inst
	end

	for _, p in layout.parts do
		local part = a.Instance.new(p.className)
		part.Name = p.name
		part.Anchored = true
		part.Size = a.Vector3.new(p.size.x, p.size.y, p.size.z)
		part.CFrame = a.CFrame.new(p.position.x, p.position.y, p.position.z)
		part.Color = a.Color3.fromRGB(p.color[1], p.color[2], p.color[3])
		part.Material = a.Enum.Material[p.material]
		part.Transparency = p.transparency
		part.CanCollide = p.canCollide
		part.CanQuery = p.canQuery
		part.CanTouch = p.canTouch
		part.CastShadow = p.castShadow
		part.TopSurface = a.Enum.SurfaceType.Smooth
		part.BottomSurface = a.Enum.SurfaceType.Smooth
		part:SetAttribute("MapRole", p.role)
		for k, v in p.attributes do
			part:SetAttribute(k, v)
		end
		if p.className == "SpawnLocation" then
			part.Neutral = true
			part.Duration = 0 -- no spawn forcefield in the blockout
		end
		if p.label then
			addLabel(a, part, p.label, p.size)
		end
		part.Parent = assert(byPath[p.path], "part container missing: " .. p.path)
	end

	root.Parent = parent
	return root
end

return MapBuilder
