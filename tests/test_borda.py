from social_choice.borda import borda
from social_choice.loader import load_toc
from social_choice.models import Profile

BURLINGTON = "data/00005-00000002.toc"

A, B, C, D, E, F = 1, 2, 3, 4, 5, 6

def test_ties_with_average_points():
    # wiki example: A > B = C > D = E = F
    profile = Profile(
        {A: "A", B: "B", C: "C", D: "D", E: "E", F: "F"},
        [([[A], [B, C], [D, E, F]], 1)],
    )
    result = borda(profile, "average")
    assert result.scores == {A: 5, B: 3.5, C: 3.5, D: 1, E: 1, F: 1}

def test_ties_with_lowest_points():
    profile = Profile(
        {A: "A", B: "B", C: "C", D: "D", E: "E", F: "F"},
        [([[A], [B, C], [D, E, F]], 1)],
    )
    result = borda(profile, "lowest")
    assert result.scores == {A: 5, B: 3, C: 3, D: 0, E: 0, F: 0}

def test_seven_voter_example():
    profile = Profile(
        {A: "A", B: "B", C: "C", D: "D"},
        [
            ([[A], [B], [C], [D]], 3),
            ([[B], [C], [D], [A]], 2),
            ([[C], [B], [D], [A]], 2),
        ],
    )
    result = borda(profile)
    assert result.scores == {A: 9, B: 16, C: 13, D: 4}
    assert result.winners == {B}

def test_tie_for_most_points():
    profile = Profile(
        {A: "A", B: "B"},
        [([[A], [B]], 2), ([[B], [A]], 2)],
    )
    result = borda(profile)
    assert result.winners == {A, B}
    assert result.unique_winner is None

def test_burlington_average():
    profile = load_toc(BURLINGTON)
    result = borda(profile, "average")
    assert result.scores == {1: 27817, 2: 30112, 3: 14454, 4: 26783, 5: 26884, 6: 8650}
    assert result.winners == {2}
    assert sum(result.scores.values()) == 15 * profile.n

def test_burlington_lowest():
    result = borda(load_toc(BURLINGTON), "lowest")
    assert result.scores == {1: 23403, 2: 26162, 3: 6804, 4: 21998, 5: 23044, 6: 665}
    assert result.winners == {2}