from .models import Profile, Result

def pairwise_matrix(profile: Profile) -> dict[int, dict[int, int]]:
    # matrix[a][b] = number of voters who rank a above b
    matrix = {a: {b: 0 for b in profile.candidates} for a in profile.candidates}
    for ranking, count in profile.rankings:
        rank = {}
        for position, tier in enumerate(ranking):
            for c in tier:
                rank[c] = position
        for a in profile.candidates:
            for b in profile.candidates:
                if rank[a] < rank[b]:
                    matrix[a][b] += count
    return matrix

def condorcet(profile: Profile) -> Result:
    matrix = pairwise_matrix(profile)
    wins = {}
    for a in matrix:
        wins[a] = 0
        for b in matrix:
            if matrix[a][b] > matrix[b][a]:
                wins[a] += 1
    # the Condorcet winner beats all m - 1 other candidates
    winners = {a for a in wins if wins[a] == profile.m - 1}
    return Result(method="condorcet", winners=winners, scores=wins, details={"matrix": matrix})
