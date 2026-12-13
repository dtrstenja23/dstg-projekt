from pathlib import Path

from social_choice.loader import load_toc
from social_choice.models import Profile
from social_choice.plurality import plurality

BURLINGTON = Path(__file__).parent.parent / "data" / "00005-00000002.toc"

A, B, C, D = 1, 2, 3, 4

def test_condorcet_loser_wins_plurality():
    profile = Profile(
        {A: "A", B: "B", C: "C", D: "D"},
        [
            ([[A], [B], [C], [D]], 3),
            ([[B], [C], [D], [A]], 2),
            ([[C], [B], [D], [A]], 2),
        ],
    )
    result = plurality(profile)
    assert result.scores == {A: 3, B: 2, C: 2, D: 0}
    assert result.winners == {A}
    assert result.details["absolute_majority"] is False


def test_absolute_majority():
    profile = Profile(
        {A: "A", B: "B"},
        [([[A], [B]], 60), ([[B], [A]], 40)],
    )
    result = plurality(profile)
    assert result.winners == {A}
    assert result.details["absolute_majority"] is True


def test_tie_for_most_votes():
    profile = Profile(
        {A: "A", B: "B", C: "C"},
        [([[A], [B], [C]], 4), ([[B], [A], [C]], 4), ([[C], [A], [B]], 1)],
    )
    result = plurality(profile)
    assert result.winners == {A, B}
    assert result.unique_winner is None
    assert result.details["absolute_majority"] is False


def test_tied_first_place_counts_only_in_total():
    profile = Profile(
        {A: "A", B: "B", C: "C"},
        [([[A, B], [C]], 3), ([[A], [B], [C]], 2)],
    )
    result = plurality(profile)
    assert result.scores == {A: 2, B: 0, C: 0}
    assert result.details["total"] == 5
    assert result.details["absolute_majority"] is False


def test_burlington():
    result = plurality(load_toc(BURLINGTON))
    assert result.scores == {1: 2585, 2: 2063, 3: 35, 4: 1306, 5: 2951, 6: 36}
    assert result.winners == {5}
    assert result.details["total"] == 8980
    assert result.details["absolute_majority"] is False
