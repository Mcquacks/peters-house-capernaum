"""Stage 6: procedural materials (no image textures), dirt and soot, and
baking each material to tileable 2048 px texture maps for export.

Each material is one recipe from params.json -> materials, built from a
few layers, all procedural noise or Voronoi:

    base     two colours blended by a noise field (mottling)
    patches  low-frequency blotches of another colour (fire clouds, stains)
    pits     round holes in some Voronoi cells (basalt vesicles)
    cracks   Voronoi cell edges, warped (drying cracks in mud)
    specks   small dots of another colour (grit in clay, charcoal in ash)
    fibre    a fine bump (cloth, wood, bark)
    weave    a true-scale weave (mats, baskets, rope), drawn in the mesh's own
             UVs so it follows each piece; its counts repeat across the tile

The same recipe is built in one of three modes:

    scene   texture space = world position. Each mesh's own vertex colours
            (from stages 2-5) become a brightness factor, so stone-to-stone
            and pot-to-pot variation survives. Dirt and soot are added on top.
    plain   world position, no per-vertex variation, no dirt (swatch spheres)
    tile    texture space = a flat torus over the bake plane's UVs, so the
            baked maps repeat with no seam (see _coords)

All texture nodes are 4D, which is what makes the torus mapping possible.
Every random offset comes from --seed.
"""

import math
import hashlib
import json
import os
import random
import types

import bpy
import numpy as np


# ------------------------------------------------------------ node helpers

class _NB:
    """A small builder over one material's node tree. Methods take either a
    socket or a plain number / colour, and return output sockets."""

    def __init__(self, mat, rng):
        self.nt = mat.node_tree
        self.nt.nodes.clear()
        self.rng = rng
        self.x = 0

    def node(self, kind, **props):
        n = self.nt.nodes.new(kind)
        n.location = (self.x, 0)
        self.x += 40
        for k, v in props.items():
            setattr(n, k, v)
        return n

    def _set(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.nt.links.new(v, sock)
        elif isinstance(v, (list, tuple)) and len(v) == 3 and sock.type == "RGBA":
            sock.default_value = (*v, 1.0)
        else:
            sock.default_value = v

    @staticmethod
    def _sock(socks, ident):
        return next(s for s in socks if s.identifier == ident)

    def math(self, op, a, b=0.0, clamp=False):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        self._set(n.inputs[0], a)
        self._set(n.inputs[1], b)
        return n.outputs[0]

    def smooth(self, v, lo, hi):
        """0 below lo, 1 above hi, smooth in between (lo > hi flips it)."""
        n = self.node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP", clamp=True)
        self._set(n.inputs[0], v)
        n.inputs[1].default_value = lo
        n.inputs[2].default_value = hi
        n.inputs[3].default_value = 0.0
        n.inputs[4].default_value = 1.0
        return n.outputs[0]

    def mix(self, fac, a, b):
        n = self.node("ShaderNodeMix", data_type="RGBA", clamp_factor=True)
        self._set(self._sock(n.inputs, "Factor_Float"), fac)
        self._set(self._sock(n.inputs, "A_Color"), a)
        self._set(self._sock(n.inputs, "B_Color"), b)
        return self._sock(n.outputs, "Result_Color")

    def mixf(self, fac, a, b):
        n = self.node("ShaderNodeMix", data_type="FLOAT", clamp_factor=True)
        self._set(self._sock(n.inputs, "Factor_Float"), fac)
        self._set(self._sock(n.inputs, "A_Float"), a)
        self._set(self._sock(n.inputs, "B_Float"), b)
        return self._sock(n.outputs, "Result_Float")

    def scale_col(self, col, f):
        n = self.node("ShaderNodeVectorMath", operation="SCALE")
        self._set(n.inputs[0], col)
        self._set(self._sock(n.inputs, "Scale"), f)
        return n.outputs[0]

    def vadd(self, a, b):
        n = self.node("ShaderNodeVectorMath", operation="ADD")
        self._set(n.inputs[0], a)
        self._set(n.inputs[1], b)
        return n.outputs[0]

    def vmul(self, a, b):
        n = self.node("ShaderNodeVectorMath", operation="MULTIPLY")
        self._set(n.inputs[0], a)
        self._set(n.inputs[1], b)
        return n.outputs[0]

    def _w(self, w):
        """A fresh W offset per texture, so layers don't line up."""
        return self.math("ADD", w, self.rng.uniform(-100.0, 100.0))

    def noise(self, vec, w, scale, detail=2.0, rough=0.5, distortion=0.0, color=False):
        n = self.node("ShaderNodeTexNoise", noise_dimensions="4D")
        self._set(n.inputs["Vector"], vec)
        self._set(n.inputs["W"], self._w(w))
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        n.inputs["Distortion"].default_value = distortion
        return n.outputs["Color" if color else "Fac"]

    def voronoi(self, vec, w, scale, feature="F1"):
        n = self.node("ShaderNodeTexVoronoi", voronoi_dimensions="4D", feature=feature)
        self._set(n.inputs["Vector"], vec)
        self._set(n.inputs["W"], self._w(w))
        n.inputs["Scale"].default_value = scale
        # Distance-to-edge has no cell colour output.
        return n.outputs["Distance"], (n.outputs["Color"] if feature == "F1" else None)

    def red(self, col):
        n = self.node("ShaderNodeSeparateColor")
        self._set(n.inputs[0], col)
        return n.outputs[0]

    def xyz(self, vec):
        n = self.node("ShaderNodeSeparateXYZ")
        self._set(n.inputs[0], vec)
        return n.outputs


# ------------------------------------------------------------ coordinates

def _coords(nb, mode, tile, grain=None):
    """(vector, w) texture space. Scene and plain: world position, w = 0.
    Tile: the bake plane's UV square wrapped onto a flat torus in 4D,
        (R cos a, R sin a, Rv cos b, Rv sin b),  a = 2 pi u,  b = 2 pi v,
    with R = tile / 2 pi. The torus is flat, so distances along the plane
    are kept and the textures look the same as in the scene, but every
    texture repeats exactly once across the tile.

    grain = s (wood): texture space is squeezed s times along the grain,
    so every feature is drawn out s times longer along it. In the scene
    the grain is each piece's long axis (point attribute 'grain', see
    _write_grain); in a baked tile it runs along V (up the map)."""
    if mode != "tile":
        pos = nb.node("ShaderNodeNewGeometry").outputs["Position"]
        if not grain:
            return pos, 0.0
        g = nb.node("ShaderNodeAttribute", attribute_name="grain", attribute_type="GEOMETRY").outputs["Vector"]
        dot = nb.node("ShaderNodeVectorMath", operation="DOT_PRODUCT")
        nb._set(dot.inputs[0], pos)
        nb._set(dot.inputs[1], g)
        along = nb.scale_col(g, nb.math("MULTIPLY", dot.outputs["Value"], 1.0 / grain - 1.0))
        return nb.vadd(pos, along), 0.0
    uv = nb.xyz(nb.node("ShaderNodeTexCoord").outputs["UV"])
    R = tile / (2 * math.pi)
    Rv = R / grain if grain else R
    a = nb.math("MULTIPLY", uv[0], 2 * math.pi)
    b = nb.math("MULTIPLY", uv[1], 2 * math.pi)
    comb = nb.node("ShaderNodeCombineXYZ")
    nb._set(comb.inputs[0], nb.math("MULTIPLY", nb.math("COSINE", a), R))
    nb._set(comb.inputs[1], nb.math("MULTIPLY", nb.math("SINE", a), R))
    nb._set(comb.inputs[2], nb.math("MULTIPLY", nb.math("COSINE", b), Rv))
    return comb.outputs[0], nb.math("MULTIPLY", nb.math("SINE", b), Rv)


# ------------------------------------------------------------ recipes

def _recipe(nb, r, vec, w):
    """Colour, roughness and height sockets for one recipe (any mode)."""
    if "warp" in r:                    # bend the space a little: less regular cells
        s, amt = r["warp"]
        off = nb.noise(vec, w, s, 2.0, color=True)
        vec = nb.vadd(vec, nb.vmul(nb.vadd(off, (-0.5, -0.5, -0.5)), (amt, amt, amt)))
    b = r["base"]
    t = nb.noise(vec, w, b["scale"], b.get("detail", 4.0), b.get("rough", 0.55), b.get("distortion", 0.0))
    col = nb.mix(nb.smooth(t, *b.get("range", [0.35, 0.65])), b["colors"][0], b["colors"][1])
    rough = r["rough"]
    height = nb.math("MULTIPLY", t, b.get("height", 0.3))

    for p in r.get("patches", []):
        m = nb.smooth(nb.noise(vec, w, p["scale"], 3.0, 0.5), p["threshold"] - p["soft"], p["threshold"] + p["soft"])
        m = nb.math("MULTIPLY", m, p["amount"])
        col = nb.mix(m, col, p["color"])
        height = nb.math("ADD", height, nb.math("MULTIPLY", m, p.get("height", 0.0)))
        if "rough" in p:
            rough = nb.mixf(m, rough, p["rough"])

    for kind in ("pits", "specks"):
        for p in r.get(kind, []):
            d, c = nb.voronoi(vec, w, p["scale"])
            keep = nb.math("LESS_THAN", nb.red(c), p["share"])
            m = nb.math("MULTIPLY", nb.smooth(d, p["radius"], p["radius"] * 0.55), keep)
            col = nb.mix(nb.math("MULTIPLY", m, p.get("amount", 1.0)), col, p["color"])
            sign = -1.0 if kind == "pits" else 1.0
            height = nb.math("ADD", height, nb.math("MULTIPLY", m, sign * p.get("depth", 0.5)))
            if "rough" in p:
                rough = nb.mixf(m, rough, p["rough"])

    for k in r.get("cracks", []):
        e, _ = nb.voronoi(vec, w, k["scale"], "DISTANCE_TO_EDGE")
        m = nb.smooth(e, k["width"], 0.0)
        # Cracks come and go along their length.
        m = nb.math("MULTIPLY", m, nb.smooth(nb.noise(vec, w, k["scale"] * 0.7, 2.0), 0.35, 0.6))
        m = nb.math("MULTIPLY", m, k["amount"])
        col = nb.mix(m, col, k["color"])
        height = nb.math("SUBTRACT", height, nb.math("MULTIPLY", m, k.get("depth", 1.0)))

    if "fibre" in r:
        s, amt = r["fibre"]
        height = nb.math("ADD", height, nb.math("MULTIPLY", nb.noise(vec, w, s, 3.0, 0.6), amt))
    return col, rough, height


def _weave(nb, k, uv, tile, col, height):
    """Lay a weave over a recipe's colour and height. u, v are in tiles.
    rush:  weft-faced plain weave. `wefts` run along v, over and under
           `warps` cords that run along u; the cords show where a weft
           passes under.
    plait: 2/2 twill of palm strips on the diagonal, `strips` to the tile
           each way, in `courses` braids laid edge to edge along u and
           joined round a cord.
    plain: coarse cloth, over one and under one, `threads` to the tile.
    rope:  three plies: `lay` and `round` stripes to the tile along u, v."""
    M, u, v = nb.math, uv[0], uv[1]

    def hump(f, p):                     # 0 at both edges of a strand, 1 on its back
        return M("POWER", M("SINE", M("MULTIPLY", f, math.pi)), p)

    def rnd(i, n, add=0.0):             # one random number per strand
        w = nb.node("ShaderNodeTexWhiteNoise", noise_dimensions="1D")
        nb._set(w.inputs["W"], M("ADD", M("FLOORED_MODULO", i, float(n)), add + nb.rng.randint(0, 999) + 0.5))
        return w.outputs["Value"]
    seam = cord = None
    if k["kind"] == "rush":
        a, b = M("MULTIPLY", u, k["wefts"]), M("MULTIPLY", v, k["warps"])
        i = M("FLOOR", a)
        prof = hump(M("FRACT", a), 0.6)
        side = M("SUBTRACT", M("MULTIPLY", M("FLOORED_MODULO", i, 2.0), 2.0), 1.0)
        und = M("MULTIPLY", M("COSINE", M("MULTIPLY", b, math.pi)), side)
        tone = rnd(i, k["wefts"])
        # Each weft is several rushes, joined at random places.
        piece = M("FLOOR", M("ADD", M("MULTIPLY", v, k["joins"]), M("MULTIPLY", tone, 7.0)))
        t2 = rnd(M("ADD", M("MULTIPLY", M("FLOORED_MODULO", i, float(k["wefts"])), k["joins"]),
                   M("FLOORED_MODULO", piece, float(k["joins"]))), k["wefts"] * k["joins"])
        tone = M("MULTIPLY", M("ADD", tone, t2), 0.5)
        h = M("MULTIPLY", prof, M("ADD", 0.7, M("MULTIPLY", und, 0.3)))
        off = M("MULTIPLY", M("ABSOLUTE", M("SUBTRACT", M("FRACT", M("ADD", b, 0.5)), 0.5)), tile / k["warps"])
        cord = M("MULTIPLY", nb.smooth(off, k["cord"] * 0.6, k["cord"] * 0.4), nb.smooth(und, 0.0, -0.4))
    elif k["kind"] == "plait":
        n = k["strips"]
        x, y = M("MULTIPLY", u, n), M("MULTIPLY", v, n)
        a, b = M("ADD", x, y), M("SUBTRACT", x, y)
        ia, ib, fa, fb = M("FLOOR", a), M("FLOOR", b), M("FRACT", a), M("FRACT", b)
        s = M("FLOORED_MODULO", M("ADD", ia, ib), 4.0)
        over = M("LESS_THAN", s, 1.5)          # strips along b on top, else those along a
        cross = nb.mixf(over, fb, fa)
        pos = nb.mixf(over, M("MULTIPLY", M("ADD", M("SUBTRACT", s, 2.0), fa), 0.5), M("MULTIPLY", M("ADD", s, fb), 0.5))
        prof = hump(cross, 0.45)
        h = M("MULTIPLY", prof, M("ADD", 0.6, M("MULTIPLY", hump(pos, 0.7), 0.4)))
        tone = nb.mixf(over, rnd(ib, n, 1000.0), rnd(ia, n))
        c = M("FRACT", M("MULTIPLY", v, k["courses"]))
        d = M("MULTIPLY", M("MINIMUM", c, M("SUBTRACT", 1.0, c)), tile / k["courses"])
        seam = nb.smooth(d, k["seam"], k["seam"] * 0.45)
        # The joining cord, pinched where the strips turn round it.
        lump = M("ADD", 0.75, M("MULTIPLY", M("COSINE", M("MULTIPLY", u, 2 * math.pi * n)), 0.25))
        h = nb.mixf(seam, h, M("MULTIPLY", nb.smooth(d, k["seam"] * 0.45, 0.0), lump))
    elif k["kind"] == "plain":              # over one, under one, `threads` to the tile each way (an even number)
        n = k["threads"]
        a, b = M("MULTIPLY", u, n), M("MULTIPLY", v, n)
        ia, ib, fa, fb = M("FLOOR", a), M("FLOOR", b), M("FRACT", a), M("FRACT", b)
        over = M("FLOORED_MODULO", M("ADD", ia, ib), 2.0)
        prof = hump(nb.mixf(over, fb, fa), 0.5)
        h = M("MULTIPLY", prof, M("ADD", 0.5, M("MULTIPLY", hump(nb.mixf(over, fa, fb), 0.7), 0.5)))
        tone = nb.mixf(over, rnd(ib, n, 1000.0), rnd(ia, n))
    else:
        f = M("FRACT", M("SUBTRACT", M("MULTIPLY", u, k["lay"]), M("MULTIPLY", v, k["round"])))
        prof = hump(f, 0.7)
        h, tone = prof, 0.5
    shade = M("ADD", 1.0 - k["tone"], M("MULTIPLY", tone, 2 * k["tone"]))
    shade = M("MULTIPLY", shade, M("ADD", k["gap"], M("MULTIPLY", prof, 1.0 - k["gap"])))
    if seam is not None:
        shade = M("MULTIPLY", shade, M("SUBTRACT", 1.0, M("MULTIPLY", seam, k["seam_dark"])))
    col = nb.scale_col(col, shade)
    if cord is not None:
        col = nb.mix(cord, col, k["cord_color"])
        h = nb.mixf(cord, h, 0.45)
    return col, M("ADD", h, height)


def _var(nb):
    """Brightness from the mesh's own vertex colours (see _write_var)."""
    return nb.node("ShaderNodeAttribute", attribute_name="var").outputs["Fac"]


def _on_sides(nb, p, sides, m):
    """Mask m, only on the near side of each wall in 'sides'."""
    for nx, ny, c in sides:
        m = nb.math("MULTIPLY", m, nb.math("GREATER_THAN", nb.math("ADD", nb.math("MULTIPLY", p[0], nx), nb.math("MULTIPLY", p[1], ny)), c))
    return m


def _grime(nb, g, col, rough, vec, w):
    """Soot round the oven and splashed dirt at the foot of walls.
    Scene mode only: both depend on where the surface is in the house."""
    pos = nb.xyz(_local(nb, g))
    nz = nb.xyz(nb.node("ShaderNodeNewGeometry").outputs["Normal"])[2]
    ox, oy = g["oven_at"]
    dx = nb.math("SUBTRACT", pos[0], ox)
    dy = nb.math("SUBTRACT", pos[1], oy)
    d = nb.math("SQRT", nb.math("ADD", nb.math("MULTIPLY", dx, dx), nb.math("MULTIPLY", dy, dy)))
    # A plume that widens as it rises and fades out by soot_height.
    reach = nb.math("ADD", g["soot_radius"], nb.math("MULTIPLY", pos[2], g["soot_spread"]))
    m = nb.math("SUBTRACT", 1.0, nb.math("DIVIDE", d, reach), clamp=True)
    m = nb.math("MULTIPLY", m, nb.math("SUBTRACT", 1.0, nb.math("DIVIDE", pos[2], g["soot_height"]), clamp=True))
    # Patchy, but never fully clean inside the plume.
    m = nb.math("MULTIPLY", m, nb.math("ADD", 0.55, nb.math("MULTIPLY", nb.smooth(nb.noise(vec, w, 3.0, 3.0), 0.3, 0.7), 0.45)))
    m = nb.math("MULTIPLY", m, g["soot_strength"])
    m = _on_sides(nb, pos, g.get("oven_sides", ()), m)
    col = nb.mix(m, col, g["soot_color"])
    rough = nb.mixf(m, rough, 1.0)
    # Dirt: on steep faces only, strongest at the ground, patchy.
    up = nb.math("SUBTRACT", 1.0, nb.math("ABSOLUTE", nz))
    low = nb.math("SUBTRACT", 1.0, nb.math("DIVIDE", pos[2], g["dirt_height"]), clamp=True)
    m = nb.math("MULTIPLY", nb.math("MULTIPLY", up, low), nb.smooth(nb.noise(vec, w, 6.0, 3.0), 0.3, 0.75))
    m = nb.math("MULTIPLY", m, g["dirt_strength"])
    col = nb.mix(m, col, g["dirt_color"])
    return col, rough


def _local(nb, g):
    """Where a surface is, in the house's own frame (a preset's house stands
    away from the origin once it is in its place)."""
    pos = nb.node("ShaderNodeNewGeometry").outputs["Position"]
    if any(g.get("origin", (0, 0))):
        pos = nb.vadd(pos, (-g["origin"][0], -g["origin"][1], 0.0))
    return pos


def _stain_group(s, g):
    """One stain as a node group, which all materials share: a house has many
    stains, and a material holding all their nodes takes minutes to make."""
    key = "stain " + hashlib.md5(json.dumps([s, g.get("origin", (0, 0))], sort_keys=True).encode()).hexdigest()[:16]
    if key in bpy.data.node_groups:
        return bpy.data.node_groups[key]
    tree = bpy.data.node_groups.new(key, "ShaderNodeTree")
    for io in ("INPUT", "OUTPUT"):
        tree.interface.new_socket("Color", in_out=io, socket_type="NodeSocketColor")
        tree.interface.new_socket("Roughness", in_out=io, socket_type="NodeSocketFloat")
    tree.interface.new_socket("Vector", in_out="INPUT", socket_type="NodeSocketVector")
    tree.interface.new_socket("W", in_out="INPUT", socket_type="NodeSocketFloat")
    nb = _NB(types.SimpleNamespace(node_tree=tree), types.SimpleNamespace(uniform=lambda a, b: 0.0))   # W comes in with its own offset
    give = nb.node("NodeGroupInput")
    col, rough, vec, w = (give.outputs[k] for k in ("Color", "Roughness", "Vector", "W"))
    M = nb.math
    p = nb.xyz(_local(nb, g))
    if "line" in s:
        d = None
        for a, b in zip(s["line"], s["line"][1:]):
            ex, ey = b[0] - a[0], b[1] - a[1]
            rx, ry = M("SUBTRACT", p[0], a[0]), M("SUBTRACT", p[1], a[1])
            t = M("DIVIDE", M("ADD", M("MULTIPLY", rx, ex), M("MULTIPLY", ry, ey)), ex * ex + ey * ey, clamp=True)
            qx, qy = M("SUBTRACT", rx, M("MULTIPLY", t, ex)), M("SUBTRACT", ry, M("MULTIPLY", t, ey))
            k = M("SQRT", M("ADD", M("MULTIPLY", qx, qx), M("MULTIPLY", qy, qy)))
            d = k if d is None else M("MINIMUM", d, k)
    else:
        dx, dy = M("SUBTRACT", p[0], s["at"][0]), M("SUBTRACT", p[1], s["at"][1])
        d = M("SQRT", M("ADD", M("MULTIPLY", dx, dx), M("MULTIPLY", dy, dy)))
    n = nb.noise(vec, w, s.get("scale", 4.0), 3.0)
    # A ragged edge: the distance itself is shaken by the noise.
    d = M("ADD", d, M("MULTIPLY", M("SUBTRACT", n, 0.5), s.get("ragged", 0.5) * s["radius"]))
    if "ring" in s:
        d = M("ABSOLUTE", M("SUBTRACT", d, s["ring"]))
    z0, z1 = s["z"]
    reach = M("ADD", s["radius"], M("MULTIPLY", M("SUBTRACT", p[2], z0, clamp=True), s.get("spread", 0.0)))
    m = nb.smooth(M("DIVIDE", d, reach), 1.0, s.get("core", 0.3))
    m = M("MULTIPLY", m, nb.smooth(p[2], z0 - 0.02, z0 + 0.01))
    m = M("MULTIPLY", m, nb.smooth(p[2], z1, z1 - s.get("fade", 0.1)))
    if "box" in s:
        for i, (lo, hi) in ((0, s["box"][:2]), (1, s["box"][2:])):
            m = M("MULTIPLY", m, M("MULTIPLY", M("GREATER_THAN", p[i], lo), M("LESS_THAN", p[i], hi)))
    m = M("MULTIPLY", m, M("ADD", 1.0 - s.get("patchy", 0.4), M("MULTIPLY", nb.smooth(n, 0.35, 0.65), s.get("patchy", 0.4))))
    m = M("MULTIPLY", m, s["strength"])
    m = _on_sides(nb, p, s.get("sides", ()), m)
    if "tint" in s:
        col = nb.scale_col(col, M("SUBTRACT", 1.0, M("MULTIPLY", m, 1.0 - s["tint"])))
    else:
        col = nb.mix(m, col, s["color"])
    rough = nb.mixf(m, rough, s["rough"])
    out = nb.node("NodeGroupOutput")
    nb._set(out.inputs["Color"], col)
    nb._set(out.inputs["Roughness"], rough)
    return tree


def _stains(nb, g, col, rough, vec, w):
    """Marks left in known places (scene mode only). Each stain spreads from
    'at', from a 'line' of points, or lies as a ring ('ring' = its radius),
    'radius' wide and growing by 'spread' for every metre above 'z'[0]. It
    fades out over the top 'fade' metres below 'z'[1], keeps inside the
    'box' [x0, x1, y0, y1], and is broken up by noise. It mixes in 'color',
    or with 'tint' darkens what is there, and moves the roughness."""
    for s in g["stains"]:
        n = nb.node("ShaderNodeGroup")
        n.node_tree = _stain_group(s, g)
        for k, v in (("Color", col), ("Roughness", rough), ("Vector", vec), ("W", nb._w(w))):
            nb._set(n.inputs[k], v)
        col, rough = n.outputs["Color"], n.outputs["Roughness"]
    return col, rough


def _mud_wash(nb, c, col, rough, height, vec, w):
    """A thin mud wash brushed over stones: thick where the point attribute
    'wash' (write_wash) is high, worn through elsewhere."""
    a = nb.node("ShaderNodeAttribute", attribute_name="wash").outputs["Fac"]
    n = nb.noise(vec, w, c["scale"], 4.0, 0.6)
    m = nb.math("MULTIPLY", nb.smooth(nb.math("ADD", a, nb.math("MULTIPLY", nb.math("SUBTRACT", n, 0.5), c["uneven"])),
                                      0.5 - c["soft"], 0.5 + c["soft"]), c["amount"])
    m = nb.math("MULTIPLY", m, nb.math("GREATER_THAN", a, 0.001))
    t = nb.smooth(nb.noise(vec, w, 5.0, 3.0), 0.35, 0.65)
    col = nb.mix(m, col, nb.mix(t, c["colors"][0], c["colors"][1]))
    return col, nb.mixf(m, rough, 0.95), nb.math("MULTIPLY", height, nb.math("SUBTRACT", 1.0, nb.math("MULTIPLY", m, 0.7)))


def write_wash(objs, rooms, c, seed):
    """Point attribute 'wash' on wall stones: 1 on faces toward a room, up to
    a wavering height, less on stones that stand out (they wear clean)."""
    from .roofs import _dist, _inside, _wave
    for o in objs:
        n = len(o.data.vertices)
        V, N = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32)
        o.data.vertices.foreach_get("co", V)
        o.data.vertices.foreach_get("normal", N)
        V, N, out = V.reshape(-1, 3), N.reshape(-1, 3), np.zeros(n, np.float32)
        if o.location.length:                        # a loose stone, with its own origin
            V = V + np.array(o.location, np.float32)
        for r in rooms:
            P = np.array(r["outline"], float)
            wave = _wave(random.Random(f"{seed}:wash:{r['id']}"), n=4, lo=0.5, hi=2.5)
            mid = P.mean(0)
            near = np.where(_inside(P, V[:, :2]) & (V[:, 2] < c["height"] + c["waver"] * 2) & (_dist(P, V[:, :2]) < c["depth"][1]))[0]
            if not len(near):
                continue
            q = V[near]
            top = c["height"] + c["waver"] * np.array([wave(p[:2]) for p in q])
            face = np.clip(((mid - q[:, :2]) * N[near, :2]).sum(1) / np.linalg.norm(mid - q[:, :2], axis=1) * 1.6 + 0.25, 0, 1)
            rim = np.clip((top - q[:, 2]) / c["fade"], 0, 1)
            deep = np.clip((c["depth"][1] - _dist(P, q[:, :2])) / (c["depth"][1] - c["depth"][0]), 0, 1)
            out[near] = np.maximum(out[near], face * rim * (0.35 + 0.65 * deep))
        a = o.data.attributes.get("wash") or o.data.attributes.new("wash", "FLOAT", "POINT")
        a.data.foreach_set("value", out)


def _wear(nb, wr, mode, col, rough, height):
    """Thresholds: tops polished smooth by feet, pits filled with dust.
    In the scene only upward faces wear; a baked tile is all worn top."""
    if mode == "tile":
        m = wr["amount"]
    else:
        nz = nb.xyz(nb.node("ShaderNodeNewGeometry").outputs["Normal"])[2]
        m = nb.math("MULTIPLY", nb.smooth(nz, *wr["normal_z"]), wr["amount"])
    col = nb.mix(m, col, wr["color"])
    rough = nb.mixf(m, rough, wr["rough"])
    height = nb.math("MULTIPLY", height, nb.math("SUBTRACT", 1.0, nb.math("MULTIPLY", m, wr["flatten"])))
    return col, rough, height


def _top_soot(nb, ts, mode, col, rough, vec, w):
    """The oven: blackened toward its top hole (scene mode: by height)."""
    if mode == "tile":
        return col, rough
    z = nb.xyz(nb.node("ShaderNodeNewGeometry").outputs["Position"])[2]
    m = nb.math("MULTIPLY", nb.smooth(z, *ts["z"]), nb.smooth(nb.noise(vec, w, 5.0, 3.0), 0.2, 0.6))
    m = nb.math("MULTIPLY", m, ts["amount"])
    return nb.mix(m, col, ts["color"]), nb.mixf(m, rough, 1.0)


def build_material(mat, name, cfg, mode, seed):
    """(Re)build one material's nodes from its recipe."""
    if hasattr(mat, "use_nodes") and not mat.use_nodes:
        mat.use_nodes = True
    r = cfg["recipes"][name]
    nb = _NB(mat, random.Random(f"{seed}:mat:{name}"))
    tile = r.get("tile", cfg["bake"]["tile"])
    vec, w = _coords(nb, "tile" if "weave" in r else mode, tile, r.get("grain"))
    col, rough, height = _recipe(nb, r, vec, w)
    if "weave" in r:
        col, height = _weave(nb, r["weave"], nb.xyz(nb.node("ShaderNodeTexCoord").outputs["UV"]), tile, col, height)
    if "wear" in r:
        col, rough, height = _wear(nb, r["wear"], mode, col, rough, height)
    if "top_soot" in r:
        col, rough = _top_soot(nb, r["top_soot"], mode, col, rough, vec, w)
    if mode == "scene":
        if "vertex" in r:              # parts painted one by one keep their own colour
            col = nb.mix(r["vertex"], col, nb.scale_col(nb.node("ShaderNodeAttribute", attribute_name="Col").outputs["Color"],
                                                        nb.math("ADD", 0.8, nb.math("MULTIPLY", nb.noise(vec, w, 9.0, 3.0), 0.4))))
        if name in cfg.get("wash", {}).get("on", []):
            col, rough, height = _mud_wash(nb, cfg["wash"], col, rough, height, vec, w)
        col = nb.scale_col(col, 1.0 if r.get("vertex", 0) > 0.5 else nb.math("MINIMUM", nb.math("MAXIMUM", _var(nb), 0.55), 1.6))
        # Instances share one mesh: vary each one's brightness a little.
        iv = cfg.get("instance_variation", 0.0)
        rnd = nb.node("ShaderNodeObjectInfo").outputs["Random"]
        col = nb.scale_col(col, nb.math("ADD", 1.0 - iv / 2, nb.math("MULTIPLY", rnd, iv)))
        if name not in cfg["grime"].get("off_the_ground", []):
            col, rough = _grime(nb, cfg["grime"], col, rough, vec, w)
        if cfg["grime"].get("stains") and name not in cfg["grime"].get("clean", []):
            col, rough = _stains(nb, cfg["grime"], col, rough, vec, w)

    bump = nb.node("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 1.0
    bump.inputs["Distance"].default_value = r["bump"]
    nb._set(bump.inputs["Height"], height)
    bsdf = nb.node("ShaderNodeBsdfPrincipled")
    nb._set(bsdf.inputs["Base Color"], col)
    nb._set(bsdf.inputs["Roughness"], rough)
    nb._set(bsdf.inputs["Normal"], bump.outputs["Normal"])
    for k, v in r.get("bsdf", {}).items():
        bsdf.inputs[k].default_value = v
    out = nb.node("ShaderNodeOutputMaterial")
    nb.nt.links.new(bsdf.outputs[0], out.inputs["Surface"])
    mat["recipe"] = name
    return mat


# ------------------------------------------------------------ scene assignment

def _write_var(mesh):
    """Point attribute 'var': each vertex's vertex-colour brightness divided
    by the median brightness of its material slot, so a recipe's colours
    stay as set in params while the variation from stages 2-5 is kept."""
    n = len(mesh.vertices)
    var = np.ones(n, np.float32)
    col = mesh.color_attributes.get("Col")
    if col is not None and col.domain == "POINT" and n:
        rgba = np.empty(n * 4, np.float32)
        col.data.foreach_get("color", rgba)
        rgba = rgba.reshape(-1, 4)
        lum = rgba[:, :3] @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        P = len(mesh.polygons)
        mi = np.empty(P, np.int32)
        mesh.polygons.foreach_get("material_index", mi)
        tot = np.empty(P, np.int32)
        mesh.polygons.foreach_get("loop_total", tot)
        lv = np.empty(len(mesh.loops), np.int32)
        mesh.loops.foreach_get("vertex_index", lv)
        slot_of_vert = np.zeros(n, np.int32)
        slot_of_vert[lv] = np.repeat(mi, tot)
        for s in np.unique(slot_of_vert):
            sel = slot_of_vert == s
            med = float(np.median(lum[sel]))
            if med > 1e-6:
                var[sel] = lum[sel] / med
    a = mesh.attributes.get("var") or mesh.attributes.new("var", "FLOAT", "POINT")
    a.data.foreach_set("value", var)


def _write_grain(mesh, cfg):
    """Point attribute 'grain': for each separate piece (a connected group
    of faces) of a material with a grain, the piece's long axis, i.e. the
    main axis of its vertex positions. A beam, plank, pole or stake has
    its grain along its length; a woven withy along its overall run."""
    names = [m.name[4:] if m and m.name.startswith("mat_") else None for m in mesh.materials]
    grained = {i for i, n in enumerate(names) if n in cfg["recipes"] and cfg["recipes"][n].get("grain")}
    if not grained:
        return
    n = len(mesh.vertices)
    co = np.empty(n * 3)
    mesh.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    P = len(mesh.polygons)
    mi = np.empty(P, np.int32)
    mesh.polygons.foreach_get("material_index", mi)
    start = np.empty(P, np.int32)
    tot = np.empty(P, np.int32)
    mesh.polygons.foreach_get("loop_start", start)
    mesh.polygons.foreach_get("loop_total", tot)
    lv = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", lv)
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    used = set()
    for f in np.nonzero(np.isin(mi, list(grained)))[0]:
        vs = lv[start[f]:start[f] + tot[f]]
        r0 = find(int(vs[0]))
        used.update(int(v) for v in vs)
        for v in vs[1:]:
            r = find(int(v))
            if r != r0:
                parent[r] = r0
    pieces = {}
    for v in used:
        pieces.setdefault(find(v), []).append(v)
    grain = np.zeros((n, 3), np.float32)
    for vs in pieces.values():
        pts = co[vs]
        if len(pts) < 2:
            continue
        _, _, vt = np.linalg.svd(pts - pts.mean(0), full_matrices=False)
        grain[vs] = vt[0]
    a = mesh.attributes.get("grain") or mesh.attributes.new("grain", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", grain.ravel())


def _by_name(name, cfg):
    """Material for an object that has no tagged slots, from its name."""
    for prefix, mat in cfg["by_name"]:
        if name.startswith(prefix):
            return mat
    return None


def prepare(obj, cfg):
    """Give a mesh its house's own versions of the materials, and the
    attributes they read."""
    for i, m in enumerate(obj.data.materials):
        k = cfg.get("swap", {}).get(m.name[4:]) if m else None
        if k:
            obj.data.materials[i] = bpy.data.materials[f"mat_{k}"]
    _write_var(obj.data)
    _write_grain(obj.data, cfg)


def apply_scene(scene, params, seed, only=None):
    """Build every scene material and put it on every mesh. Objects whose
    parts were tagged while building (roofs, openings, courtyard) already
    have empty slots named mat_<recipe>; the rest are matched by name."""
    cfg = params["materials"]
    cfg["grime"].setdefault("oven_at", params["court"]["oven"]["at"])   # soot centres on the oven
    if only is not None:           # just these objects; the materials exist already
        for obj in only:
            if obj.type == "MESH" and not obj.data.materials:
                m = _by_name(obj.name, cfg)
                if m:
                    obj.data.materials.append(bpy.data.materials[f"mat_{m}"])
        return []
    for name in cfg["recipes"]:
        mat = bpy.data.materials.get(f"mat_{name}") or bpy.data.materials.new(f"mat_{name}")
        build_material(mat, name, cfg, "scene", seed)
    missing, done = [], set()
    for obj in scene.objects:
        if obj.type != "MESH" or obj.data.name in done:
            continue
        done.add(obj.data.name)       # instances share their mesh: once each
        if not obj.data.materials:
            m = _by_name(obj.name, cfg)
            if m is None:
                missing.append(obj.name)
                continue
            obj.data.materials.append(bpy.data.materials[f"mat_{m}"])
        prepare(obj, cfg)
    if missing:
        print(f"[materials] no material for: {missing}")
    return missing


# ------------------------------------------------------------ baking

def _gpu(scene):
    """Use a GPU for Cycles if this machine has one; else the CPU."""
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == kind]
            if devs:
                for d in prefs.devices:
                    d.use = d.type == kind
                scene.cycles.device = "GPU"
                return kind
        except TypeError:
            continue
    scene.cycles.device = "CPU"
    return "CPU"


def _bake_plane(scene):
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    plane = bpy.context.active_object
    plane.name = "bake_plane"
    return plane


# Map name, Cycles bake type, colour space.
_MAPS = [("BaseColor", "DIFFUSE", "sRGB"), ("Roughness", "ROUGHNESS", "Non-Color"),
         ("Normal", "NORMAL", "Non-Color")]


def bake_all(params, outdir, seed, only=None):
    """Bake every recipe (or just those named in `only`) in tile mode to <outdir>/<recipe>_<Map>.png.
    Run in an empty scene (only the bake plane), so Cycles has nothing
    else to load. Normal maps are DirectX style (green down), as Unreal
    expects. Returns {recipe: {map: path}}."""
    cfg = params["materials"]
    bc = cfg["bake"]
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    device = _gpu(scene)
    scene.cycles.samples = bc["samples"]
    scene.render.bake.margin = 0
    scene.render.bake.use_clear = True
    scene.render.bake.normal_space = "TANGENT"
    scene.render.bake.normal_g = "NEG_Y"
    plane = _bake_plane(scene)
    os.makedirs(outdir, exist_ok=True)
    out = {}
    for name in only or cfg["recipes"]:
        mat = build_material(bpy.data.materials.new(f"bake_{name}"), name, cfg, "tile", seed)
        plane.data.materials.clear()
        plane.data.materials.append(mat)
        out[name] = {}
        for label, kind, space in _MAPS:
            img = bpy.data.images.new(f"{name}_{label}", bc["size"], bc["size"], alpha=False,
                                      float_buffer=False)
            img.colorspace_settings.name = space
            node = mat.node_tree.nodes.new("ShaderNodeTexImage")
            node.image = img
            mat.node_tree.nodes.active = node
            kw = {"pass_filter": {"COLOR"}} if kind == "DIFFUSE" else {}
            bpy.ops.object.bake(type=kind, **kw)
            path = os.path.join(outdir, f"{name}_{label}.png")
            img.filepath_raw = path
            img.file_format = "PNG"
            img.save()
            mat.node_tree.nodes.remove(node)
            out[name][label] = path
        print(f"[bake] {name} ({device})")
    bpy.data.objects.remove(plane)
    return out


def baked_material(name, maps):
    """A material that shows the baked maps (for the swatch sheet), so the
    sheet checks the bake itself. The DirectX normal map's green is flipped
    back for Blender."""
    mat = bpy.data.materials.new(f"baked_{name}")
    if hasattr(mat, "use_nodes") and not mat.use_nodes:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new

    def tex(label, space):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(maps[label], check_existing=True)
        n.image.colorspace_settings.name = space
        return n

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    L(tex("BaseColor", "sRGB").outputs["Color"], bsdf.inputs["Base Color"])
    L(tex("Roughness", "Non-Color").outputs["Color"], bsdf.inputs["Roughness"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    L(tex("Normal", "Non-Color").outputs["Color"], sep.inputs[0])
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    L(sep.outputs[1], inv.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineColor")
    L(sep.outputs[0], comb.inputs[0])
    L(inv.outputs[0], comb.inputs[1])
    L(sep.outputs[2], comb.inputs[2])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    L(comb.outputs[0], nmap.inputs["Color"])
    L(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    L(bsdf.outputs[0], out.inputs["Surface"])
    return mat
