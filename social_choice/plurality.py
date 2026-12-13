from .models import Profile, Result

def plurality(profile: Profile) -> Result:
    votes = {c: 0 for c in profile.candidates}
    total = 0

    for ranking, count in profile.rankings:
        total += count
        first_tier = ranking[0]
        # a tie for first place gives no vote, but still counts towards the total
        if len(first_tier) == 1:
            votes[first_tier[0]] += count

    most = max(votes.values())
    leaders = frozenset(c for c in votes if votes[c] == most)
    absolute_majority = len(leaders) == 1 and most > total / 2

    return Result(
        method="plurality",
        winners=leaders,
        scores=votes,
        details={"total": total, "absolute_majority": absolute_majority},
    )
