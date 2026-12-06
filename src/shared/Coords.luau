--!strict
-- Helpers for manifest data. Manifests are already converted to Roblox space (studs, Y-up):
-- Blender (x, y, z) Z-up  ->  Roblox (x, z, -y).
local Coords = {}

function Coords.vec(a: { number }): Vector3
	return Vector3.new(a[1], a[2], a[3])
end

-- Blender camera focal length (36 mm sensor, horizontal fit, 16:9 render) -> Roblox vertical FieldOfView.
function Coords.lensToFov(lensMm: number): number
	local sensorH = 36 * 9 / 16
	return math.deg(2 * math.atan((sensorH / 2) / lensMm))
end

function Coords.lookAt(position: { number }, target: { number }): CFrame
	return CFrame.lookAt(Coords.vec(position), Coords.vec(target))
end

return Coords
