from .models import Profile, Result

def borda(profile: Profile, tie_rule: str = "average") -> Result:
    m = profile.m
    scores = {c: 0 for c in profile.candidates}

    for ranking, count in profile.rankings:
        position = 1
        for tier in ranking:
            points = [m - p for p in range(position, position + len(tier))]
            
            if tie_rule == "average":
                tier_points = sum(points) / len(tier)
            else:
                tier_points = min(points)
            for c in tier:
                scores[c] += tier_points * count
            position += len(tier)

    most = max(scores.values())
    winners = {c for c in scores if scores[c] == most}

    return Result(
        method="borda",
        winners=winners,
        scores=scores,
        details={"tie_rule": tie_rule},
    )
