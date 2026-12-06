"""Modular futuristic architecture kit.

Every function returns a *mesh datablock* (built once, cached, shared by all copies).
Place copies with core.place(name, mesh, loc, rot).  Pieces sit on z=0 and are centred
on X/Y unless noted, so pivots are consistent for Roblox (pivot = base centre).
"""
import math
from .core import (bm_box, box, cyl, ring, prism, torus, loft_profile, kit_mesh, join_mesh,
                   mesh_from_bm, obj, TAU)
from .materials import M


def _J(key, fn):
    return kit_mesh(key, lambda: join_mesh("KIT_" + key, fn()))


def chamfer_rect(w, d, c):
    """Rectangle with chamfered corners (counter-clockwise), centred."""
    x, y = w / 2, d / 2
    return [(-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c)]


# ------------------------------------------------------------------ floors & platforms
def floor_tile(size=16, theme="nexus"):
    def b():
        base = "Floor" if theme == "nexus" else "Concrete"
        seam = "FloorDark" if theme == "nexus" else "DarkMetal"
        p = [box("t", (size - 0.3, size - 0.3, 1), (0, 0, -1), M(base), bevel=0.12, z0=True),
             box("s1", (size, 0.25, 0.9), (0, size / 2 - 0.1, -0.95), M(seam), z0=True),
             box("s2", (0.25, size, 0.9), (size / 2 - 0.1, 0, -0.95), M(seam), z0=True),
             box("in", (size * 0.5, size * 0.5, 0.06), (0, 0, 0), M(base if theme == "nexus" else "DarkMetal"),
                 bevel=0.03, z0=True)]
        return p
    return _J(f"floor_{size}_{theme}", b)


def platform_disc(r, h=3, theme="nexus", light="Cyan"):
    def b():
        top = "Floor" if theme == "nexus" else "Concrete"
        side = "Graphite" if theme == "nexus" else "DarkMetal"
        p = [cyl("top", r, 0.6, (0, 0, -0.6), M(top), n=96, bevel=0.15),
             cyl("body", r - 0.4, h - 0.6, (0, 0, -h), M(side), n=96, r2=r - 0.4),
             loft_profile("under", [(r - 0.6, -h), (r * 0.55, -h - r * 0.18), (r * 0.25, -h - r * 0.22), (0.01, -h - r * 0.22)],
                          n=64, mat=M(side)),
             ring("lip", r - 0.05, r + 0.35, 0.35, (0, 0, -1.1), M(light), n=96)]
        return p
    return _J(f"disc_{r}_{h}_{theme}_{light}", b)


def stair(width=16, rise=6, run=12):
    def b():
        steps = int(rise)
        return [box(f"st{i}", (width, run / steps, (i + 1) * rise / steps), (0, -run / 2 + (i + 0.5) * run / steps, 0),
                    M("PearlPanel"), bevel=0.06, z0=True) for i in range(steps)]
    return _J(f"stair_{width}_{rise}_{run}", b)


# ------------------------------------------------------------------ walls, panels, windows
def wall_panel(w=16, h=24, theme="nexus"):
    """Layered armour wall: structural core, chamfered pearl plates, light slit, top cap."""
    def b():
        core, plate, acc = (("Graphite", "PearlPanel", "Cyan") if theme == "nexus" else ("DarkMetal", "RustBronze", "Corrupt"))
        p = [box("core", (w, 1.2, h), (0, 0.6, 0), M(core), bevel=0.1, z0=True)]
        rows = [(0.6, h * 0.42), (h * 0.47, h * 0.40)]
        for i, (z0, hh) in enumerate(rows):
            pl = prism(f"pl{i}", chamfer_rect(w - 1.4, hh, 1.2), 0.6, (0, -0.0, 0), M(plate), bevel=0.08)
            pl.rotation_euler = (math.pi / 2, 0, 0)
            pl.location = (0, 0.05, z0 + hh / 2)
            p.append(pl)
        p.append(box("slit", (w - 3, 0.2, 0.35), (0, -0.62, h * 0.445), M(acc), z0=True))
        p.append(box("cap", (w + 0.4, 2.0, 0.8), (0, 0.6, h), M(core), bevel=0.15, z0=True))
        return p
    return _J(f"wall_{w}_{h}_{theme}", b)


def window_strip(w=16, h=10):
    def b():
        p = [box("glass", (w, 0.3, h), (0, 0, 0), M("Glass"), z0=True),
             box("sill", (w + 0.4, 1.4, 0.6), (0, 0, -0.6), M("Silver"), bevel=0.1, z0=True),
             box("head", (w + 0.4, 1.4, 0.6), (0, 0, h), M("Silver"), bevel=0.1, z0=True)]
        for i in range(5):
            x = -w / 2 + i * w / 4
            p.append(box(f"m{i}", (0.5, 1.0, h), (x, 0, 0), M("Silver"), bevel=0.08, z0=True))
        return p
    return _J(f"window_{w}_{h}", b)


def column(h=24, r=1.6, theme="nexus"):
    def b():
        main, acc = ("Pearl", "Cyan") if theme == "nexus" else ("DarkMetal", "Corrupt")
        return [cyl("base", r * 1.6, 1.2, (0, 0, 0), M("Graphite"), n=8, bevel=0.1),
                cyl("shaft", r, h - 2.4, (0, 0, 1.2), M(main), n=8, bevel=0.1),
                ring("band", r * 0.98, r * 1.08, 0.5, (0, 0, h * 0.62), M(acc), n=8),
                cyl("cap", r * 1.4, 1.2, (0, 0, h - 1.2), M("Graphite"), n=8, r2=r * 1.7)]
    return _J(f"col_{h}_{r}_{theme}", b)


def strut(h=20, lean=6, w=2.2, theme="nexus"):
    """Angled structural pylon with a custom tapered silhouette (side profile extruded)."""
    def b():
        mat = "Graphite" if theme == "nexus" else "RustBronze"
        prof = [(-w, 0), (w, 0), (w * 0.6 + lean, h), (-w * 0.6 + lean, h)]
        s = prism("strut", prof, w, (0, w / 2, 0), M(mat), bevel=0.15)
        s.rotation_euler = (math.pi / 2, 0, 0)
        return [s]
    return _J(f"strut_{h}_{lean}_{w}_{theme}", b)


# ------------------------------------------------------------------ circulation
def railing(length=16, theme="nexus"):
    def b():
        metal = "Silver" if theme == "nexus" else "RustBronze"
        p = [box("rail", (length, 0.5, 0.4), (0, 0, 3.3), M(metal), bevel=0.1, z0=True)]
        if theme == "nexus":
            p.append(box("glass", (length - 0.4, 0.15, 2.6), (0, 0, 0.5), M("Glass"), z0=True))
            p.append(box("glow", (length, 0.2, 0.12), (0, -0.2, 3.2), M("CyanSoft"), z0=True))
        for i in range(3):
            p.append(box(f"post{i}", (0.4, 0.4, 3.4), (-length / 2 + 0.3 + i * (length - 0.6) / 2, 0, 0), M(metal),
                         bevel=0.08, z0=True))
        return p
    return _J(f"rail_{length}_{theme}", b)


def bridge(length=48, width=14, theme="nexus"):
    """Bridge deck running along Y, with truss sides, railings and underside light."""
    def b():
        deck, truss, acc = (("Floor", "Graphite", "Cyan") if theme == "nexus" else ("Concrete", "RustBronze", "Ember"))
        p = [box("deck", (width, length, 1.2), (0, 0, -1.2), M(deck), bevel=0.1, z0=True),
             box("keel", (width * 0.5, length, 2.5), (0, 0, -3.7), M(truss), bevel=0.2, z0=True),
             box("glow", (width * 0.3, length, 0.2), (0, 0, -3.9), M(acc), z0=True)]
        for side in (-1, 1):
            x = side * (width / 2 - 0.3)
            p.append(box(f"beam{side}", (0.8, length, 1.4), (x, 0, -2.4), M(truss), bevel=0.1, z0=True))
            n = int(length // 8)
            for i in range(n + 1):
                y = -length / 2 + i * length / n
                p.append(box(f"p{side}{i}", (0.5, 0.5, 3.5), (x, y, 0), M("Silver" if theme == "nexus" else "RustBronze"),
                             bevel=0.08, z0=True))
            p.append(box(f"r{side}", (0.5, length, 0.45), (x, 0, 3.4), M("Silver" if theme == "nexus" else "RustBronze"),
                         bevel=0.1, z0=True))
            if theme == "nexus":
                p.append(box(f"g{side}", (0.15, length, 2.6), (x, 0, 0.5), M("Glass"), z0=True))
        return p
    return _J(f"bridge_{length}_{width}_{theme}", b)


def conduit(length=32, r=0.9, theme="nexus"):
    """Energy conduit along X: shell segments with a glowing core and clamps."""
    def b():
        shell, core = ("Silver", "Cyan") if theme == "nexus" else ("RustBronze", "Corrupt")
        rot = (0, math.pi / 2, 0)
        p = [cyl("core", r * 0.55, length, (-length / 2, 0, 0), M(core), n=12, rot=rot)]
        n = max(2, int(length // 6))
        for i in range(n):
            x = -length / 2 + (i + 0.5) * length / n
            p.append(cyl(f"sh{i}", r, length / n * 0.62, (x - length / n * 0.31, 0, 0), M(shell), n=16, rot=rot))
            p.append(cyl(f"cl{i}", r * 1.25, 0.6, (x + length / n * 0.42, 0, 0), M("Graphite"), n=8, rot=rot))
        return p
    return _J(f"conduit_{length}_{r}_{theme}", b)


# ------------------------------------------------------------------ tech props
def holo_display(w=8, h=5, theme="nexus"):
    def b():
        holo = "Hologram" if theme == "nexus" else "Corrupt"
        p = [cyl("ped", 1.4, 1.0, (0, 0, 0), M("Graphite"), n=8, bevel=0.1),
             cyl("stem", 0.35, 3.0, (0, 0, 1.0), M("Silver"), n=8),
             box("frame", (w + 0.6, 0.5, 0.4), (0, 0, 3.8), M("Graphite"), bevel=0.1, z0=True),
             box("holo", (w, 0.05, h), (0, 0, 4.3), M(holo), z0=True)]
        for i in range(4):
            p.append(box(f"ln{i}", (w * (0.4 + 0.12 * i), 0.08, 0.25), (-w * 0.05 * i, -0.06, 5.0 + i * 0.9),
                         M("Cyan" if theme == "nexus" else "WarnRed"), z0=True))
        return p
    return _J(f"holo_{w}_{h}_{theme}", b)


def light_post(h=14, theme="nexus"):
    def b():
        acc = "Cyan" if theme == "nexus" else "Ember"
        return [cyl("base", 1.1, 0.8, (0, 0, 0), M("Graphite"), n=8, bevel=0.1),
                cyl("pole", 0.35, h - 2, (0, 0, 0.8), M("Silver"), n=8, r2=0.25),
                torus("halo", 1.3, 0.22, (0, 0, h - 0.8), M(acc), n=24, m=6),
                cyl("cap", 0.5, 0.6, (0, 0, h - 1.2), M("Graphite"), n=8)]
    return _J(f"lightpost_{h}_{theme}", b)


def lab_console(theme="nexus"):
    def b():
        scr = "CyanSoft" if theme == "nexus" else "Corrupt"
        desk = prism("desk", [(-3, -1.5), (3, -1.5), (3, 1.2), (-3, 1.2)], 3.2, (0, 0, 0), M("PearlPanel" if theme == "nexus" else "DarkMetal"), bevel=0.15)
        top = box("top", (6.4, 3.4, 0.3), (0, 0, 3.2), M("Graphite"), bevel=0.08, z0=True)
        s = box("screen", (5.4, 0.25, 2.6), (0, 0.6, 3.6), M("Graphite"), bevel=0.08, z0=True)
        s2 = box("glow", (5.0, 0.05, 2.2), (0, 0.45, 3.8), M(scr), z0=True)
        s.rotation_euler = s2.rotation_euler = (math.radians(-15), 0, 0)
        return [desk, top, s, s2]
    return _J(f"console_{theme}", b)


def generator(theme="nexus"):
    """Industrial generator block: housing, vent fins, coolant pipes, glowing core window."""
    def b():
        body, acc = ("Graphite", "Emerald") if theme == "nexus" else ("RustBronze", "Ember")
        p = [box("house", (10, 7, 8), (0, 0, 0), M(body), bevel=0.4, z0=True),
             box("win", (4, 0.3, 3), (0, -3.6, 3), M(acc), z0=True)]
        for i in range(6):
            p.append(box(f"fin{i}", (0.4, 7.4, 2.4), (-4 + i * 1.6, 0, 8), M("Silver" if theme == "nexus" else "DarkMetal"), z0=True))
        for side in (-1, 1):
            p.append(cyl(f"pipe{side}", 0.8, 9, (side * 5.6, 0, 0), M("Silver" if theme == "nexus" else "RustBronze"), n=12))
        return p
    return _J(f"generator_{theme}", b)


def crate(theme="nexus"):
    def b():
        body = "PearlPanel" if theme == "nexus" else "RustBronze"
        return [box("c", (5, 5, 5), (0, 0, 0), M(body), bevel=0.3, z0=True),
                box("band", (5.2, 5.2, 0.5), (0, 0, 2.2), M("Graphite"), z0=True)]
    return _J(f"crate_{theme}", b)


def mannequin(height=5.5, mat="Mannequin"):
    """Scale-reference silhouette (player = 5.5 studs)."""
    def b():
        s = height / 5.5
        return [cyl("legs", 0.9 * s, 2.4 * s, (0, 0, 0), M(mat), n=12),
                cyl("torso", 1.2 * s, 2.0 * s, (0, 0, 2.4 * s), M(mat), n=12, r2=1.0 * s),
                loft_profile("head", [(0.01, 0), (0.6 * s, 0.15 * s), (0.75 * s, 0.55 * s), (0.6 * s, 0.95 * s), (0.01, 1.1 * s)],
                             n=16, loc=(0, 0, 4.4 * s), mat=M(mat))]
    return _J(f"mannequin_{height}_{mat}", b)


def tower(seed, h=200, w=40, theme="nexus", lod=0):
    """Skyline tower: stacked tapering chamfered tiers, vertical fins, light bands.
    lod=1 -> background silhouette version (few tris)."""
    import random as _r
    rnd = _r.Random(seed)

    def b():
        body, band = ("Pearl", "Cyan") if theme == "nexus" else ("DarkMetal", "Corrupt")
        p = []
        tiers = rnd.randint(3, 5)
        z = 0
        cw = w
        for t in range(tiers):
            th = h / tiers * rnd.uniform(0.8, 1.2)
            c = cw * rnd.uniform(0.12, 0.25)
            pr = prism(f"t{t}", chamfer_rect(cw, cw * rnd.uniform(0.7, 1.0), c), th, (0, 0, z), M(body if t % 2 == 0 else "PearlPanel"))
            p.append(pr)
            if lod == 0:
                p.append(prism(f"b{t}", chamfer_rect(cw + 0.6, cw * 0.72 + 0.6, c), 0.8, (0, 0, z + th - 2), M(band)))
                for f in range(4):
                    a = f * math.pi / 2
                    p.append(box(f"fin{t}{f}", (1.2, 2.5, th * 0.8), (math.cos(a) * cw * 0.5, math.sin(a) * cw * 0.4, z + th * 0.1),
                                 M("Graphite"), z0=True))
            z += th
            cw *= rnd.uniform(0.68, 0.85)
        p.append(cyl("spire", cw * 0.15, h * 0.18, (0, 0, z), M("Silver"), n=8, r2=0.2))
        if lod == 0:
            p.append(torus("crown", cw * 0.45, 0.6, (0, 0, z + 2), M(band), n=24, m=6))
        return p
    return _J(f"tower_{seed}_{h}_{w}_{theme}_{lod}", b)
