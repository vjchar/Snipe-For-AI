"""Reusable signature-part builders shared by character designs (helmets, plates, pauldrons, rings).

Designs pass proportions as fractions of H so parts scale with the character. These are building blocks,
not finished designs: every character composes them differently and adds unique pieces.
"""
import math
from mathutils import Vector as V

from . import geo

FWD, UP, X = V((0, 1, 0)), V((0, 0, 1)), (1, 0, 0)


def helmet_shell(c, prof, p=2.4, role="armor", name="Helmet", n=28, bevel=0.0025):
    """prof = [(z, rx, ry, oy)] in H fractions. Returns the shell object."""
    h = c.h
    path = [(V((0, h(oy), h(z))), h(rx), h(ry), p) for z, rx, ry, oy in prof]
    return c.put(geo.loft(name, path, n, c.m(role), ref=X), "Head", "Helmet", bevel=h(bevel))


def visor(c, shell, z0, z1, rx, ry, width=140, oy=0.006, p=2.4, role="visor", name="Visor", cut=True):
    """Boolean visor slot through `shell` + recessed glowing band."""
    h = c.h
    band = [(V((0, h(oy), h(z0))), h(rx), h(ry), p), (V((0, h(oy), h(z1))), h(rx), h(ry), p)]
    if cut:
        cutter = geo.shell_dir(name + "_Cutter", [(q[0],) + tuple(x + h(.012) for x in q[1:3]) + q[3:] for q in band], FWD, width + 4,
                               h(.03), 20, c.m("dark"), ref=X)
        c.put(cutter, "Head", "Helmet")
        geo.boolean_cut(shell, cutter)
        shell.modifiers.move(len(shell.modifiers) - 1, 0)
    return c.put(geo.shell_dir(name, [(q[0],) + tuple(x - h(.004) for x in q[1:3]) + q[3:] for q in band], FWD, width, h(.006), 20,
                               c.m(role), ref=X), "Head", "Helmet")


def head_core(c, z0=.88, z1=.98, r=.05):
    h = c.h
    c.put(geo.loft("Head_Core", [(V((0, h(.004), h(z0))), h(r * .9), h(r), 2.2), (V((0, h(.004), h((z0 + z1) / 2))), h(r * 1.05), h(r * 1.2), 2.2),
                                 (V((0, 0, h(z1))), h(r * .8), h(r), 2.2)], 16, c.m("dark"), ref=X), "Head", "Body")


def torso_plate(c, name, rings, direction, width, role="armor", thick=.011, bevel=.003, bone="UpperTorso", layer="Armor", n=12):
    """rings = [(z, rx, ry, p, ox, oy)] in H fractions (ox/oy optional)."""
    h = c.h
    path = [(V((0, 0, h(r[0]))), h(r[1]), h(r[2]), r[3]) + tuple(h(x) for x in r[4:6]) for r in rings]
    return c.put(geo.shell_dir(name, path, V(direction), width, h(thick), n, c.m(role), ref=X), bone, layer, bevel=h(bevel) if bevel else None)


def pauldron_dome(c, s, prof, width, p, role, tag, d=(0.72, 0, -0.69), up=(0.55, 0, 1), off=(0, 0, 0), thick=.011, n=16, start=-.03,
                  length=.15, bevel=.003):
    """Shoulder shell along the upper-arm direction. prof = [(t, rx, ry)] in H fractions."""
    J, h = c.J, c.h
    sd = "L" if s < 0 else "R"
    sh = J[sd + "_shoulder"]
    dv = V((s * d[0], d[1], d[2])).normalized()
    a = sh + dv * h(start) + V((s * h(off[0]), h(off[1]), h(off[2])))
    b = a + dv * h(length)
    path = geo.seg_path(a, b, [(t, h(rx), h(ry)) for t, rx, ry in prof], p)
    return c.put(geo.shell_dir(f"Pauldron_{sd}_{tag}", path, V((s * up[0], up[1], up[2])), width, h(thick), n, c.m(role)),
                 c.bone_side(s, "UpperArm"), "Armor", bevel=h(bevel) if bevel else None)


def ring(c, name, center, normal, r_in, r_out, depth, role, bone, layer="Accessories", a0=0.0, a1=math.tau, n=32, p=2.0, stage=1,
         up=(0, 0, 1)):
    h = c.h
    return c.put(geo.arc_ring(name, center, normal, h(r_in), h(r_out), h(depth), a0, a1, n, c.m(role), up=up, p=p), bone, layer,
                 stage=stage)


def lens(c, name, center, normal, r, role="energy", bezel_role="trim", bone="Head", layer="Helmet", depth=.006):
    h = c.h
    nv = V(normal).normalized()
    c.put(geo.arc_ring(name + "_Bezel", center, nv, h(r * .7), h(r * 1.25), h(depth), 0, math.tau, 16, c.m(bezel_role)), bone, layer)
    c.put(geo.cyl_ax(name, center - nv * h(depth * .5), center + nv * h(depth * .3), h(r * .75), 14, c.m(role), ref=(0, 0, 1)
                     if abs(nv.z) < .9 else (0, 1, 0)), bone, layer)
