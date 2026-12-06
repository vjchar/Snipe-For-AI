"""Character material library + mutation variants.

Two representations of every material:
  * Blender preview shader (Cycles, procedural micro-detail) - built by `material()`
  * Roblox runtime spec - a swatch in a per-character palette atlas (ColorMap/MetalnessMap/RoughnessMap for
    SurfaceAppearance) or a Neon/ForceField part for emissive roles. Procedural Blender detail does NOT
    transfer; the runtime keeps colour/metalness/roughness per role and recreates glow with Neon + Bloom.

A character has a palette: role -> (library type, hex colour). Roles are stable across all characters so the
runtime, the atlas layout and the mutation system can address them:
"""
import bpy

ROLES = ["armor", "armor2", "metal", "body", "joint", "accent", "energy", "visor", "holo", "crystal", "dark", "trim"]
GLOW_ROLES = {"energy", "visor", "holo"}          # exported as separate Neon / ForceField meshes
ATLAS_GRID = 4                                   # 4x4 swatches of 64 px -> 256 px atlas (12 roles used)

# library type -> base shader parameters
LIBRARY = {
    "ceramic":   dict(metal=0.0, rough=0.30, coat=0.6, bump=0.04, noise=6.0, desc="Futuristic ceramic armour (pearl/ivory)"),
    "brushed":   dict(metal=1.0, rough=0.34, aniso=0.6, bump=0.03, noise=40.0, desc="Brushed metal"),
    "polished":  dict(metal=1.0, rough=0.12, bump=0.01, noise=20.0, desc="Polished alloy"),
    "graphite":  dict(metal=0.25, rough=0.48, bump=0.06, noise=90.0, desc="Graphite composite (weave micro-bump)"),
    "steel":     dict(metal=0.85, rough=0.45, bump=0.08, noise=14.0, desc="Industrial steel"),
    "joint":     dict(metal=0.6, rough=0.55, bump=0.05, noise=60.0, desc="Mechanical joint (dark actuator metal)"),
    "energy":    dict(emit=9.0, desc="Energy reactor emission"),
    "visor":     dict(emit=4.0, visor=True, desc="Visor glass with scanline emission"),
    "holo":      dict(emit=3.0, alpha=0.35, desc="Holographic surface"),
    "damaged":   dict(metal=0.8, rough=0.62, bump=0.2, noise=10.0, scratches=True, desc="Damaged metal"),
    "corrupted": dict(metal=0.7, rough=0.4, bump=0.12, noise=8.0, cracks=True, desc="Corrupted alloy (emissive cracks)"),
    "crystal":   dict(transmission=0.85, rough=0.05, emit=0.6, desc="Crystalline armour"),
    "celestial": dict(metal=0.4, rough=0.18, coat=1.0, emit=0.25, bump=0.02, noise=4.0, desc="Celestial alloy"),
}

# Roblox runtime mapping per library type (SurfaceAppearance swatch values or Neon/ForceField glow parts)
RUNTIME = {
    "ceramic": ("SurfaceAppearance", 0.0, 0.30), "brushed": ("SurfaceAppearance", 1.0, 0.34),
    "polished": ("SurfaceAppearance", 1.0, 0.12), "graphite": ("SurfaceAppearance", 0.25, 0.48),
    "steel": ("SurfaceAppearance", 0.85, 0.45), "joint": ("SurfaceAppearance", 0.6, 0.55),
    "damaged": ("SurfaceAppearance", 0.8, 0.62), "corrupted": ("SurfaceAppearance", 0.7, 0.4),
    "crystal": ("Glass", 0.0, 0.05), "celestial": ("SurfaceAppearance", 0.4, 0.18),
    "energy": ("Neon", 0.0, 0.0), "visor": ("Neon", 0.0, 0.0), "holo": ("ForceField", 0.0, 0.0),
}


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


def _principled(nt):
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs["Surface"])
    return bsdf


def _set(bsdf, key, val):
    if key in bsdf.inputs:
        bsdf.inputs[key].default_value = val


def material(name, lib, hex_color):
    """Create/refresh a Blender preview material of a library type."""
    L = LIBRARY[lib]
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = _principled(nt)
    col = srgb(hex_color)
    m["sfa_lib"] = lib
    m["sfa_hex"] = hex_color
    m.diffuse_color = col
    _set(bsdf, "Base Color", col)
    _set(bsdf, "Metallic", L.get("metal", 0.0))
    _set(bsdf, "Roughness", L.get("rough", 0.4))
    _set(bsdf, "Coat Weight", L.get("coat", 0.0))
    _set(bsdf, "Anisotropic", L.get("aniso", 0.0))
    if "emit" in L:
        _set(bsdf, "Emission Color", col)
        _set(bsdf, "Emission Strength", L["emit"])
        if L.get("visor"):
            # dark glass with emissive horizontal scanlines
            _set(bsdf, "Base Color", (0.01, 0.012, 0.015, 1))
            _set(bsdf, "Roughness", 0.08)
            wave = nt.nodes.new("ShaderNodeTexWave")
            wave.wave_type = "BANDS"
            wave.bands_direction = "Z"
            wave.inputs["Scale"].default_value = 18.0
            ramp = nt.nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].position = 0.35
            ramp.color_ramp.elements[0].color = (0.45, 0.45, 0.45, 1)
            ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
            mul = nt.nodes.new("ShaderNodeMath")
            mul.operation = "MULTIPLY"
            mul.inputs[1].default_value = L["emit"]
            nt.links.new(wave.outputs["Fac"], ramp.inputs[0])
            nt.links.new(ramp.outputs[0], mul.inputs[0])
            nt.links.new(mul.outputs[0], bsdf.inputs["Emission Strength"])
    if "alpha" in L:
        _set(bsdf, "Alpha", L["alpha"])
        m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    if "transmission" in L:
        _set(bsdf, "Transmission Weight", L["transmission"])
        _set(bsdf, "IOR", 1.45)
    if L.get("bump"):
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = L.get("noise", 10.0)
        tex.inputs["Detail"].default_value = 6.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = L["bump"]
        bump.inputs["Distance"].default_value = 0.02
        nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        # subtle roughness breakup
        rmap = nt.nodes.new("ShaderNodeMapRange")
        rmap.inputs["To Min"].default_value = L.get("rough", 0.4) * 0.85
        rmap.inputs["To Max"].default_value = L.get("rough", 0.4) * 1.15
        nt.links.new(tex.outputs["Fac"], rmap.inputs["Value"])
        nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])
        if L.get("scratches") or L.get("cracks"):
            vor = nt.nodes.new("ShaderNodeTexVoronoi")
            vor.feature = "DISTANCE_TO_EDGE"
            vor.inputs["Scale"].default_value = 7.0
            ramp = nt.nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].position = 0.0
            ramp.color_ramp.elements[1].position = 0.04
            ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
            ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
            nt.links.new(vor.outputs["Distance"], ramp.inputs[0])
            if L.get("cracks"):
                _set(bsdf, "Emission Color", srgb("#B03CFF"))
                nt.links.new(ramp.outputs[0], bsdf.inputs["Emission Strength"])
            else:
                nt.links.new(ramp.outputs[0], bump.inputs["Height"])
    return m


# ------------------------------------------------------------------ mutations
# Each mutation rewrites role specs (lib, hex). They change surface *treatment*, not just hue.
def _mut_chrome(role, lib, hx):
    if role in ("armor", "armor2", "trim"):
        return "polished", "#D9DEE5"
    if role in ("metal", "accent"):
        return "polished", "#8E98A4"
    return lib, hx


def _mut_golden(role, lib, hx):
    if role in ("armor", "armor2"):
        return "polished", "#E3B54B"
    if role in ("metal", "trim", "accent"):
        return "brushed", "#B9872E"
    if role in ("energy", "visor"):
        return lib, "#FFC86B"
    return lib, hx


def _mut_neon(role, lib, hx):
    if role in ("armor", "armor2"):
        return "graphite", "#16181D"
    if role in ("energy", "visor", "accent", "trim"):
        return "energy" if role != "visor" else "visor", "#39FF88" if role != "accent" else "#FF2BD6"
    return lib, hx


def _mut_glitched(role, lib, hx):
    if role in ("armor2", "accent"):
        return "holo", "#4DF2FF"
    if role in ("energy", "visor"):
        return lib, "#FF2BD6"
    return lib, hx


def _mut_corrupted(role, lib, hx):
    if role in ("armor", "armor2"):
        return "corrupted", "#2A2230"
    if role in ("metal", "trim", "body", "joint"):
        return "damaged", "#3B3540"
    if role in ("energy", "visor", "accent"):
        return lib if role != "accent" else "energy", "#B03CFF"
    return lib, hx


def _mut_celestial(role, lib, hx):
    if role in ("armor", "armor2"):
        return "celestial", "#F7F4FF"
    if role in ("metal", "trim"):
        return "polished", "#E8D9A8"
    if role in ("energy", "visor", "accent"):
        return lib if role != "accent" else "energy", "#BFD6FF"
    return lib, hx


def _mut_quantum(role, lib, hx):
    if role in ("armor2", "trim"):
        return "crystal", "#7FE7FF"
    if role in ("energy", "visor", "accent"):
        return lib if role != "accent" else "energy", "#7F5CFF"
    return lib, hx


def _mut_singularity(role, lib, hx):
    if role in ("armor", "armor2"):
        return "polished", "#0B0B10"
    if role in ("metal", "trim"):
        return "polished", "#F2F2F2"
    if role in ("energy", "visor", "accent"):
        return lib if role != "accent" else "energy", "#FFFFFF"
    return lib, hx


MUTATIONS = {
    "standard": (lambda r, l, h: (l, h), "Faction palette as designed"),
    "chrome": (_mut_chrome, "Mirror-polished alloy armour, darker polished mechanics"),
    "golden": (_mut_golden, "Gold alloy armour, brushed bronze mechanics, warm energy"),
    "neon": (_mut_neon, "Black composite armour with saturated neon trims"),
    "glitched": (_mut_glitched, "Secondary armour becomes offset hologram; runtime adds positional jitter"),
    "corrupted": (_mut_corrupted, "Damaged/corrupted alloys, violet unstable energy, emissive cracks"),
    "celestial": (_mut_celestial, "Luminous white alloy, champagne trims, starlight energy"),
    "quantum": (_mut_quantum, "Crystalline secondary armour, violet quantum energy"),
    "singularity": (_mut_singularity, "Event-horizon black polish with white energy (endgame)"),
}


def resolve(palette, mutation="standard"):
    fn = MUTATIONS[mutation][0]
    return {r: fn(r, *palette[r]) for r in palette}


def build(cid, palette, mutation="standard"):
    """Create/refresh one Blender material per role: '<CID>_<role>'. Re-running a mutation edits in place."""
    spec = resolve(palette, mutation)
    return {r: material(f"{cid}_{r}", *spec[r]) for r in spec}


def runtime_spec(palette, mutation="standard"):
    spec = resolve(palette, mutation)
    out = {}
    for r, (lib, hx) in spec.items():
        kind, metal, rough = RUNTIME[lib]
        idx = ROLES.index(r)
        out[r] = {"library": lib, "hex": hx, "roblox": kind, "metalness": metal, "roughness": rough,
                  "glow": r in GLOW_ROLES or kind in ("Neon", "ForceField"),
                  "atlas_cell": [idx % ATLAS_GRID, idx // ATLAS_GRID]}
    return out
