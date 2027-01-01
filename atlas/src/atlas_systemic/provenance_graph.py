"""Finite declared common-failure graph; no empirical independence inference.

Edges node -> dependency are transitive. Every named vertex is one potential
failure cause (including local signer failure). A failed ancestor can corrupt
every downstream observation. Unknown lineage is not silently independent.
"""
from dataclasses import dataclass
from itertools import combinations
from functools import lru_cache

@dataclass(frozen=True)
class Graph:
    # sorted tuple of (node, sorted tuple of dependencies); None means unknown.
    edges: tuple

    @classmethod
    def from_mapping(cls, edges):
        if type(edges) is not dict or not 1<=len(edges)<=20:
            raise ValueError("graph bounded to 20 nodes")
        if any(type(k) is not str or not k for k in edges):
            raise ValueError("node names")
        normalized=[]
        for k,v in edges.items():
            if v is not None:
                if type(v) is not list or any(type(a) is not str or a not in edges for a in v) or len(set(v))!=len(v):
                    raise ValueError("dependency list")
                v=tuple(sorted(v))
            normalized.append((k,v))
        g=cls(tuple(sorted(normalized)))
        for k in edges:g.ancestors(k)
        return g

    def ancestors(self, node):
        mapping=dict(self.edges)
        if node not in mapping:raise ValueError("unknown node")
        @lru_cache(None)
        def walk(k,path):
            if k in path:raise ValueError("cycle")
            deps=mapping[k]
            if deps is None:return None
            a={k};unknown=False
            # Even if one path is unknown, validate cycles on other paths.
            for d in deps:
                b=walk(d,path+(k,))
                if b is None:unknown=True
                else:a.update(b)
            return None if unknown else frozenset(a)
        return walk(node,())

    def minimum_cover(self, endorsers):
        """Minimum number of modeled failure vertices able to corrupt all.

        Return a deterministic minimum set; None if some lineage unknown.
        The search is bounded by 20 vertices and accommodates non-disjoint
        multi-parent dependencies (unlike treating each role as one domain).
        """
        roles=tuple(endorsers)
        if not roles or len(set(roles))!=len(roles):raise ValueError("distinct nonempty endorsers")
        a=[self.ancestors(r) for r in roles]
        if any(v is None for v in a):return None
        pool=sorted(set.union(*(set(v) for v in a)))
        for size in range(1,len(roles)+1):
            for combo in combinations(pool,size):
                if all(set(combo)&v for v in a):return combo
        raise AssertionError("local failures always form a cover")

    def robust(self, endorsers, budget):
        if type(budget) is not int or budget<0:raise ValueError("failure budget")
        cover=self.minimum_cover(endorsers)
        return cover is not None and len(cover)>budget

    def affected(self, failures, roles):
        if not set(failures)<=set(dict(self.edges)):raise ValueError("unknown cause")
        a={r:self.ancestors(r) for r in roles}
        if any(x is None for x in a.values()):raise ValueError("unknown lineage")
        return tuple(r for r in roles if a[r]&set(failures))

    def mapping(self):
        return {k:None if v is None else list(v) for k,v in self.edges}
