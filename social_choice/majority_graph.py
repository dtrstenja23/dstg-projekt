from itertools import combinations

def majority_graph(matrix: dict[int, dict[int, int]]) -> dict[tuple[int, int], int]:
    # edge a -> b with weight d(a, b) when a beats b in the pairwise comparison
    edges = {}
    for a in matrix:
        for b in matrix:
            if matrix[a][b] > matrix[b][a]:
                edges[(a, b)] = matrix[a][b] - matrix[b][a]
    return edges

def triangles(candidates: list[int], edges: dict) -> list[tuple[int, int, int]]:
    found = []
    for a, b, c in combinations(candidates, 3):
        if (a, b) in edges and (b, c) in edges and (c, a) in edges:
            found.append((a, b, c))
        elif (a, c) in edges and (c, b) in edges and (b, a) in edges:
            found.append((a, c, b))
    return found

def collective_ranking(candidates: list[int], edges: dict) -> list[list[int]] | None:
    #topological sort: repeatedly take the candidates nobody remaining beats;
    #none means the graph has a cycle
    remaining = set(candidates)
    ranking = []
    while remaining:
        tier = [c for c in remaining if not any((b, c) in edges for b in remaining)]
        if not tier:
            return None
        ranking.append(sorted(tier))
        remaining -= set(tier)
    return ranking
