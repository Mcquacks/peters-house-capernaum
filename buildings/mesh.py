"""One growing mesh with a material and a colour for every piece. Material
names are the recipes in params.json (slots named mat_<recipe>), as in the houses."""

import bpy
import numpy as np

from house.walls import set_point_colors

GREY = (0.5, 0.5, 0.5)


class Mesh:
    def __init__(self):
        self.V, self.C, self.n = [], [], 0
        self.F, self.M, self.S, self.U = [], [], [], []

    def add(self, V, F, mat, rgb=GREY, smooth=False, uv=None):
        """Vertices (n, 3), faces (one list or array of index tuples), one colour or one for each vertex."""
        V = np.asarray(V, float)
        if not len(V) or not len(F):
            return
        self.V.append(V)
        self.C.append(np.broadcast_to(np.asarray(rgb, float), (len(V), 3)))
        for i, f in enumerate(F):
            self.F.append(tuple(int(j) + self.n for j in f))
            self.U.append(None if uv is None else uv[i])
        self.M += [mat] * len(F)
        self.S += [smooth] * len(F)
        self.n += len(V)

    def add_tris(self, V, F, mat, rgb, smooth=True):
        self.add(V, F, mat, rgb, smooth)

    def join(self, other, move):
        """Everything of another mesh, its points moved by move(points)."""
        self.V += [move(V) for V in other.V]
        self.C += other.C
        self.F += [tuple(j + self.n for j in f) for f in other.F]
        self.M, self.S, self.U = self.M + other.M, self.S + other.S, self.U + other.U
        self.n += other.n

    def split(self, limit):
        """Hands over what is in it as meshes of about limit faces each; no piece is cut in two."""
        ends = np.cumsum([len(V) for V in self.V])
        first = np.fromiter((f[0] for f in self.F), np.int64, len(self.F))
        owner = np.searchsorted(ends, first, side="right")                 # the piece each face belongs to
        assert (np.diff(owner) >= 0).all()
        out, a = [], 0
        while a < len(self.F):
            b = min(a + limit, len(self.F))
            b = len(self.F) if b == len(self.F) else int(np.searchsorted(owner, owner[b - 1], side="right"))
            p, q = int(owner[a]), int(owner[b - 1]) + 1
            base = int(ends[p - 1]) if p else 0
            m = Mesh()
            m.V, m.C = self.V[p:q], self.C[p:q]
            m.F = [tuple(i - base for i in f) for f in self.F[a:b]]
            m.M, m.S, m.U, m.n = self.M[a:b], self.S[a:b], self.U[a:b], int(ends[q - 1]) - base
            out.append(m)
            a = b
        self.__init__()
        return out

    def object(self, name, collection):
        me = bpy.data.meshes.new(name)
        V = np.concatenate(self.V)
        lens = np.array([len(f) for f in self.F])
        flat = np.fromiter((i for f in self.F for i in f), np.int32, lens.sum())
        me.vertices.add(len(V))
        me.vertices.foreach_set("co", V.astype(np.float32).ravel())
        me.loops.add(len(flat))
        me.loops.foreach_set("vertex_index", flat)
        me.polygons.add(len(lens))
        me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(lens)[:-1]]))
        me.update(calc_edges=True)
        me.polygons.foreach_set("use_smooth", np.array(self.S))
        names = sorted(set(self.M))
        for k in names:
            me.materials.append(bpy.data.materials.get(f"mat_{k}") or bpy.data.materials.new(f"mat_{k}"))
        at = {k: i for i, k in enumerate(names)}
        me.polygons.foreach_set("material_index", np.array([at[k] for k in self.M]))
        if any(u is not None for u in self.U):
            uv = np.zeros((len(flat), 2), np.float32)
            s = 0
            for n, u in zip(lens, self.U):
                if u is not None:
                    uv[s:s + n] = u
                s += n
            me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.ravel())
        set_point_colors(me, np.concatenate([np.concatenate(self.C), np.ones((len(V), 1))], 1))
        me.validate()
        o = bpy.data.objects.new(name, me)
        collection.objects.link(o)
        return o
