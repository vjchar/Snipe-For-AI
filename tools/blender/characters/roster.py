"""Character roster source of truth (plain Python, no Blender). Writes assets/manifests/characters/registry.json.

  python3 tools/blender/characters/roster.py

Static *definitions* only. Player-owned *instances* (level, xp, evolution stage reached, mutation, nickname...)
are a separate runtime type (src/shared/characters/Types.luau) and are never stored here.
IDs are AI_0001..AI_9999 (capacity for 150+ without renumbering); ids are permanent once published.
Real-world AI products are design inspirations only and are deliberately NOT recorded in runtime data.
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))

RARITIES = ["common", "uncommon", "rare", "epic", "legendary", "mythic", "ascended", "singularity"]
FACTIONS = {
    "neural_order": dict(name="The Neural Order", palette=["pearl", "silver", "graphite"], accents=["emerald", "cyan", "amber", "violet"]),
    "rogue_network": dict(name="Rogue Network", palette=["dark metal"], accents=["crimson", "white"]),
    "architects": dict(name="The Architects", palette=["crystal", "iridescent"], accents=["violet", "cobalt"]),
    "code_collective": dict(name="Code Collective", palette=["industrial steel"], accents=["blue", "orange", "green"]),
    "ascended": dict(name="The Ascended", palette=["celestial white", "gold"], accents=["halo white"]),
}
# class -> base stats (hp, power, speed, intellect, defense) on a 0-100 scale before rarity multipliers
CLASS_STATS = {
    "Adaptive Commander": (80, 78, 70, 92, 72), "Tactical Guardian": (92, 62, 58, 85, 95), "Dual Intelligence": (74, 80, 76, 88, 66),
    "Chaos Assault": (70, 94, 84, 66, 58), "Precision Hunter": (66, 90, 78, 86, 56), "Reality Architect": (72, 88, 64, 98, 70),
    "Berserker": (88, 92, 70, 54, 70), "Assassin": (58, 90, 96, 70, 48), "Hybrid": (76, 76, 76, 76, 76), "Scout": (60, 60, 94, 80, 52),
    "Support": (72, 50, 70, 82, 70), "Hacker": (58, 72, 82, 90, 50), "Engineer": (76, 66, 60, 90, 80), "Time Controller": (70, 84, 80, 96, 62),
    "Constructor": (78, 70, 58, 86, 84), "Sonic Assault": (64, 86, 82, 70, 56), "Medic": (78, 48, 66, 94, 74), "Strategist": (70, 82, 70, 99, 68),
    "Assault": (74, 74, 72, 58, 70),
}
RARITY_MULT = {"common": 1.0, "uncommon": 1.05, "rare": 1.1, "epic": 1.18, "legendary": 1.28, "mythic": 1.4, "ascended": 1.5, "singularity": 1.65}

# key, display, faction, class, rarity, rig, height, ultimate, model status
ROSTER = [
    ("nexus", "NEXUS", "neural_order", "Adaptive Commander", "legendary", "standard_humanoid", 7.0, "ABSOLUTE INTELLIGENCE", "modeled"),
    ("clarion", "CLARION", "neural_order", "Tactical Guardian", "legendary", "heavy_humanoid", 7.4, "COGNITIVE SANCTUARY", "modeled"),
    ("geminix", "GEMINIX", "architects", "Dual Intelligence", "legendary", "standard_humanoid", 7.1, "TWIN REALITY", "modeled"),
    ("gravox", "GRAVOX", "rogue_network", "Chaos Assault", "legendary", "agile_humanoid", 7.3, "CHAOS PROTOCOL", "modeled"),
    ("abyss_seek", "ABYSS-SEEK", "rogue_network", "Precision Hunter", "legendary", "standard_humanoid", 7.1, "DEEP NEURAL ANALYSIS", "modeled"),
    ("dreamforge", "DREAMFORGE", "architects", "Reality Architect", "mythic", "floating_intelligence", 7.6, "INFINITE IMAGINATION", "modeled"),
    ("lam_x", "LAM-X", "code_collective", "Berserker", "epic", "heavy_humanoid", 7.6, "OPEN WEIGHT FRENZY", "planned"),
    ("mistrax", "MISTRAX", "rogue_network", "Assassin", "epic", "agile_humanoid", 6.9, "NORTHWIND CUT", "planned"),
    ("quenix", "QUENIX", "architects", "Hybrid", "epic", "standard_humanoid", 7.0, "THOUSAND QUESTIONS", "planned"),
    ("perplex", "PERPLEX", "neural_order", "Scout", "rare", "agile_humanoid", 6.6, "SOURCE STORM", "planned"),
    ("co_pilot_x", "CO-PILOT X", "code_collective", "Support", "epic", "standard_humanoid", 6.9, "SECOND SEAT", "planned"),
    ("codestrike", "CODESTRIKE", "code_collective", "Hacker", "rare", "agile_humanoid", 6.7, "CURSOR LOCK", "planned"),
    ("dev_one", "DEV-ONE", "code_collective", "Engineer", "epic", "heavy_humanoid", 7.0, "AUTONOMOUS BUILD", "planned"),
    ("temporis", "TEMPORIS", "ascended", "Time Controller", "mythic", "floating_intelligence", 7.5, "FRAME ZERO", "planned"),
    ("pixelforge", "PIXELFORGE", "architects", "Constructor", "epic", "heavy_humanoid", 7.2, "CANVAS COLLAPSE", "planned"),
    ("sonar", "SONAR", "rogue_network", "Sonic Assault", "rare", "standard_humanoid", 6.8, "RESONANCE DROP", "planned"),
    ("biocore", "BIOCORE", "neural_order", "Medic", "legendary", "standard_humanoid", 7.0, "PROTEIN FOLD", "planned"),
    ("zero_prime", "ZERO PRIME", "ascended", "Strategist", "mythic", "floating_intelligence", 7.4, "SELF-PLAY ASCENSION", "planned"),
    ("echo", "ECHO", "code_collective", "Support", "common", "compact", 4.6, "ECHO FIELD", "modeled"),
    ("prototype_01", "PROTOTYPE-01", "code_collective", "Assault", "common", "standard_humanoid", 6.8, "OVERCLOCK BURST", "modeled"),
]
# names that need extra IP review before public release (closer to existing product names)
IP_REVIEW = {"co_pilot_x": "Name close to an existing product mark; rename candidate before public release.",
             "dreamforge": "Common English compound also used as an event name by an unrelated company; check before release.",
             "perplex": "Check against existing product marks.", "sonar": "Generic word, also an existing product name; check."}

ABILITIES = {
    "nexus": ["Adaptive Protocol (passive: adapts resistances to the last damage type)", "Neural Command (buff allies)",
              "Holo Tactics (projected tactical map)"],
    "clarion": ["Aegis Reason (passive: shields absorb first hit)", "Shield Orbit (shields intercept)", "Calm Directive (cleanse allies)"],
    "geminix": ["Two Minds (passive: alternates blade/emitter stance)", "Split Form", "Twin Pulse"],
    "gravox": ["Unstable Core (passive: damage rises as health falls)", "Shard Burst", "Fracture Dash"],
    "abyss_seek": ["Deep Sight (passive: reveals weak points)", "Lure Ping", "Pressure Strike"],
    "dreamforge": ["Lucid Form (passive: hovers over hazards)", "Shard Aperture", "Prompt Construct"],
    "echo": ["Resonant Friend (passive: heals nearby allies slowly)", "Ping Pulse", "Repeat Last"],
    "prototype_01": ["Upgrade Ready (passive: accepts hardpoint upgrades)", "Overclock", "Rail Shot"],
}


def build():
    out = []
    for i, (key, name, fac, cls, rar, rigf, h, ult, status) in enumerate(ROSTER, start=1):
        base = CLASS_STATS[cls]
        m = RARITY_MULT[rar]
        cid = key.upper()
        built = status == "modeled"
        ab = ABILITIES.get(key, [f"{cls} passive (TBD)", "Active 1 (TBD)", "Active 2 (TBD)"])
        out.append({
            "id": f"AI_{i:04d}", "key": key, "displayName": name, "faction": fac, "class": cls, "rarity": rar,
            "rigFamily": rigf, "heightStuds": h,
            "baseStats": dict(zip(("health", "power", "speed", "intellect", "defense"), (round(x * m) for x in base))),
            "abilities": {"passive": ab[0], "active": ab[1:], "ultimate": ult},
            "evolution": {"maxStage": 5, "stages": [f"{name} {r}" for r in ("I", "II", "III", "IV", "V")]},
            "mutations": ["standard", "chrome", "golden", "neon", "glitched", "corrupted", "celestial", "quantum", "singularity"],
            "model": {"status": status, "manifest": f"assets/manifests/characters/{cid}.json" if built else None,
                      "source": f"assets/blender/characters/{key}/{key}.blend" if built else None, "assetIds": None},
            "ipReview": IP_REVIEW.get(key, "standard review"),
        })
    return out


if __name__ == "__main__":
    reg = {"version": 1, "capacity": 9999, "rarities": RARITIES, "factions": FACTIONS, "characters": build()}
    p = os.path.join(ROOT, "assets/manifests/characters/registry.json")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(reg, open(p, "w"), indent=1)
    print("wrote", p, len(reg["characters"]), "characters")
