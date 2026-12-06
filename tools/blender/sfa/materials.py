"""Shared material library for both worlds.

Each entry also records the Roblox runtime equivalent (built-in Material enum + colour),
written to assets/manifests/materials.json so Studio assembly uses the same palette.
Procedural shader detail here is for Blender previews only; Roblox gets flat colour +
built-in material (or a SurfaceAppearance texture set later).
"""
import bpy


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# name: (hex, roughness, metallic, emission_strength, roblox_material, extra)
PALETTE = {
    # Nexus Prime
    "Pearl":        ("E9ECEF", 0.32, 0.0, 0, "SmoothPlastic", {"Coat Weight": 0.4}),
    "PearlPanel":   ("D9DEE3", 0.40, 0.0, 0, "SmoothPlastic", {}),
    "Graphite":     ("2B2F36", 0.45, 0.3, 0, "Metal", {}),
    "GraphiteDark": ("181B20", 0.55, 0.2, 0, "Metal", {}),
    "Silver":       ("B8C0C8", 0.22, 1.0, 0, "Metal", {}),
    "Glass":        ("A8D8F0", 0.03, 0.0, 0, "Glass", {"Transmission Weight": 0.9, "IOR": 1.45}),
    "Floor":        ("C9CED4", 0.5, 0.0, 0, "SmoothPlastic", {}),
    "FloorDark":    ("3A3F47", 0.6, 0.1, 0, "Slate", {}),
    "Cyan":         ("27E1FF", 0.3, 0.0, 6, "Neon", {}),
    "CyanSoft":     ("27E1FF", 0.3, 0.0, 2, "Neon", {}),
    "Emerald":      ("19F5A0", 0.3, 0.0, 6, "Neon", {}),
    "Violet":       ("9B5CFF", 0.3, 0.0, 5, "Neon", {}),
    "Gold":         ("E4B85A", 0.25, 1.0, 0, "Metal", {}),
    "Hologram":     ("5AE8FF", 0.1, 0.0, 3, "ForceField", {"Alpha": 0.35}),
    "Portal":       ("7FF6FF", 0.1, 0.0, 8, "ForceField", {"Alpha": 0.85}),
    "Grass":        ("4E8F5C", 0.8, 0.0, 0, "Grass", {}),
    "Water":        ("1A4A66", 0.05, 0.0, 0, "Glass", {"Transmission Weight": 0.3}),
    "Mannequin":    ("FF8A3D", 0.6, 0.0, 0, "SmoothPlastic", {}),
    # Forgotten Network
    "DarkMetal":    ("26232A", 0.55, 0.8, 0, "DiamondPlate", {}),
    "RustBronze":   ("6E4A2E", 0.75, 0.6, 0, "CorrodedMetal", {}),
    "Concrete":     ("4A4750", 0.85, 0.0, 0, "Concrete", {}),
    "Corrupt":      ("B03CFF", 0.3, 0.0, 7, "Neon", {}),
    "WarnRed":      ("FF3B30", 0.3, 0.0, 6, "Neon", {}),
    "Ember":        ("FF8A2A", 0.3, 0.0, 5, "Neon", {}),
    "Debris":       ("3A3438", 0.9, 0.3, 0, "Slate", {}),
    "RestoredCyan": ("27E1FF", 0.3, 0.0, 6, "Neon", {}),
}

_CACHE = {}


def M(name):
    """Get (or create once) a material from the palette."""
    if name in _CACHE and _CACHE[name].name in bpy.data.materials:
        return _CACHE[name]
    hexc, rough, metal, emit, _rb, extra = PALETTE[name]
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    col = (*srgb(hexc), 1)
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = emit
    for k, v in extra.items():
        b.inputs[k].default_value = v
    m.diffuse_color = col
    _CACHE[name] = m
    return m


def clear_cache():
    _CACHE.clear()


def manifest():
    return {n: {"hex": "#" + v[0], "roughness": v[1], "metallic": v[2], "emission": v[3],
                "roblox_material": v[4], "transparency": round(1 - v[5].get("Alpha", 1.0), 2)}
            for n, v in PALETTE.items()}
