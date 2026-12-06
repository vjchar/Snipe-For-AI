--!strict
-- Applies a LightingProfile (src/shared/LightingProfiles.luau) to Lighting and its post-effects.
local Lighting = game:GetService("Lighting")
local Profiles = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared").LightingProfiles)

local LightingController = {}

local function ensure<T>(className: string, name: string): T
	local inst = Lighting:FindFirstChild(name)
	if not inst then
		inst = Instance.new(className)
		inst.Name = name
		inst.Parent = Lighting
	end
	return inst :: any
end

function LightingController.apply(profileName: string): boolean
	local p = Profiles[profileName]
	if not p then
		warn("[LightingController] unknown profile " .. profileName)
		return false
	end
	Lighting.ClockTime = p.ClockTime
	Lighting.Brightness = p.Brightness
	Lighting.Ambient = p.Ambient
	Lighting.OutdoorAmbient = p.OutdoorAmbient
	Lighting.ColorShift_Top = p.ColorShift_Top
	Lighting.EnvironmentDiffuseScale = p.EnvironmentDiffuseScale
	Lighting.EnvironmentSpecularScale = p.EnvironmentSpecularScale
	Lighting.ExposureCompensation = p.ExposureCompensation
	local atm = ensure("Atmosphere", "SFA_Atmosphere") :: Atmosphere
	atm.Density, atm.Offset, atm.Color, atm.Decay, atm.Glare, atm.Haze =
		p.Atmosphere.Density, p.Atmosphere.Offset, p.Atmosphere.Color, p.Atmosphere.Decay, p.Atmosphere.Glare, p.Atmosphere.Haze
	local bloom = ensure("BloomEffect", "SFA_Bloom") :: BloomEffect
	bloom.Intensity, bloom.Size, bloom.Threshold = p.Bloom.Intensity, p.Bloom.Size, p.Bloom.Threshold
	local cc = ensure("ColorCorrectionEffect", "SFA_ColorCorrection") :: ColorCorrectionEffect
	cc.Brightness, cc.Contrast, cc.Saturation, cc.TintColor =
		p.ColorCorrection.Brightness, p.ColorCorrection.Contrast, p.ColorCorrection.Saturation, p.ColorCorrection.TintColor
	Lighting:SetAttribute("SFA_Profile", profileName)
	return true
end

return LightingController
