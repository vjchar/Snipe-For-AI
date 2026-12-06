--!strict
-- Lighting profiles referenced by world_registry.json (lighting_profile) and documented in ART_BIBLE.md.
-- Values are starting points matched to the Blender previews; tune in Studio. Applied by LightingController.
export type Profile = {
	ClockTime: number,
	Brightness: number,
	Ambient: Color3,
	OutdoorAmbient: Color3,
	ColorShift_Top: Color3,
	EnvironmentDiffuseScale: number,
	EnvironmentSpecularScale: number,
	ExposureCompensation: number,
	Atmosphere: { Density: number, Offset: number, Color: Color3, Decay: Color3, Glare: number, Haze: number },
	Bloom: { Intensity: number, Size: number, Threshold: number },
	ColorCorrection: { Brightness: number, Contrast: number, Saturation: number, TintColor: Color3 },
}

local P: { [string]: Profile } = {
	NexusDay = {
		ClockTime = 14.5, Brightness = 3, ExposureCompensation = 0.1,
		Ambient = Color3.fromRGB(120, 130, 145), OutdoorAmbient = Color3.fromRGB(160, 175, 195),
		ColorShift_Top = Color3.fromRGB(255, 250, 240), EnvironmentDiffuseScale = 1, EnvironmentSpecularScale = 1,
		Atmosphere = { Density = 0.28, Offset = 0.2, Color = Color3.fromRGB(199, 214, 232), Decay = Color3.fromRGB(120, 150, 190), Glare = 0.2, Haze = 1.2 },
		Bloom = { Intensity = 0.6, Size = 28, Threshold = 1.6 },
		ColorCorrection = { Brightness = 0, Contrast = 0.08, Saturation = 0.05, TintColor = Color3.fromRGB(255, 255, 255) },
	},
	NexusGateActive = {
		ClockTime = 14.5, Brightness = 2.6, ExposureCompensation = 0,
		Ambient = Color3.fromRGB(110, 130, 160), OutdoorAmbient = Color3.fromRGB(140, 170, 210),
		ColorShift_Top = Color3.fromRGB(200, 240, 255), EnvironmentDiffuseScale = 1, EnvironmentSpecularScale = 1,
		Atmosphere = { Density = 0.32, Offset = 0.2, Color = Color3.fromRGB(180, 220, 245), Decay = Color3.fromRGB(90, 160, 220), Glare = 0.4, Haze = 1.4 },
		Bloom = { Intensity = 0.9, Size = 36, Threshold = 1.3 },
		ColorCorrection = { Brightness = 0.02, Contrast = 0.12, Saturation = 0.1, TintColor = Color3.fromRGB(235, 248, 255) },
	},
	ForgottenDusk = {
		ClockTime = 18.2, Brightness = 1.8, ExposureCompensation = -0.1,
		Ambient = Color3.fromRGB(70, 50, 60), OutdoorAmbient = Color3.fromRGB(120, 80, 70),
		ColorShift_Top = Color3.fromRGB(255, 150, 90), EnvironmentDiffuseScale = 0.8, EnvironmentSpecularScale = 1,
		Atmosphere = { Density = 0.42, Offset = 0.1, Color = Color3.fromRGB(190, 120, 90), Decay = Color3.fromRGB(90, 50, 110), Glare = 0.6, Haze = 2.2 },
		Bloom = { Intensity = 0.8, Size = 30, Threshold = 1.2 },
		ColorCorrection = { Brightness = -0.02, Contrast = 0.18, Saturation = -0.05, TintColor = Color3.fromRGB(255, 232, 215) },
	},
	ForgottenArena = {
		ClockTime = 19.0, Brightness = 1.4, ExposureCompensation = -0.2,
		Ambient = Color3.fromRGB(60, 40, 70), OutdoorAmbient = Color3.fromRGB(100, 60, 80),
		ColorShift_Top = Color3.fromRGB(255, 120, 80), EnvironmentDiffuseScale = 0.7, EnvironmentSpecularScale = 1,
		Atmosphere = { Density = 0.5, Offset = 0.05, Color = Color3.fromRGB(160, 90, 120), Decay = Color3.fromRGB(80, 30, 110), Glare = 0.8, Haze = 2.6 },
		Bloom = { Intensity = 1, Size = 34, Threshold = 1.1 },
		ColorCorrection = { Brightness = -0.03, Contrast = 0.22, Saturation = 0, TintColor = Color3.fromRGB(255, 220, 220) },
	},
}

return table.freeze(P)
