from social_choice.condorcet import condorcet, pairwise_matrix
from social_choice.loader import load_toc
from social_choice.models import Profile

BURLINGTON = "data/00005-00000002.toc"

A, B, C, D = 1, 2, 3, 4

def test_seven_voter_example():
    profile = Profile(
        {A: "A", B: "B", C: "C", D: "D"},
        [
            ([[A], [B], [C], [D]], 3),
            ([[B], [C], [D], [A]], 2),
            ([[C], [B], [D], [A]], 2),
        ],
    )
    matrix = pairwise_matrix(profile)
    assert matrix[A][B] == 3 and matrix[B][A] == 4
    assert matrix[B][C] == 5 and matrix[C][B] == 2
    assert matrix[C][D] == 7 and matrix[D][C] == 0

    result = condorcet(profile)
    assert result.scores == {A: 0, B: 3, C: 2, D: 1}
    assert result.winners == {B}

def test_tied_candidates_are_not_counted():
    profile = Profile({A: "A", B: "B", C: "C"}, [([[A, B], [C]], 1)])
    matrix = pairwise_matrix(profile)
    assert matrix[A][B] == 0 and matrix[B][A] == 0
    assert matrix[A][C] == 1 and matrix[B][C] == 1

def test_paradox_has_no_winner():
    # A > B, B > C and C > A, each by 2 votes to 1
    profile = Profile(
        {A: "A", B: "B", C: "C"},
        [
            ([[A], [B], [C]], 1),
            ([[B], [C], [A]], 1),
            ([[C], [A], [B]], 1),
        ],
    )
    result = condorcet(profile)
    assert result.scores == {A: 1, B: 1, C: 1}
    assert result.winners == set()
    assert result.unique_winner is None

def test_wiki_paradox_with_five_voters():
    result = condorcet(load_toc("data/condorcet-paradox.toc"))
    matrix = result.details["matrix"]
    assert matrix[A][B] == 3 and matrix[B][A] == 2
    assert matrix[B][C] == 4 and matrix[C][B] == 1
    assert matrix[C][A] == 3 and matrix[A][C] == 2
    assert result.winners == set()

def test_equal_pair_blocks_winner():
    profile = Profile({A: "A", B: "B"}, [([[A], [B]], 2), ([[B], [A]], 2)])
    assert condorcet(profile).winners == set()

def test_burlington():
    result = condorcet(load_toc(BURLINGTON))
    matrix = result.details["matrix"]
    assert matrix[2][1] == 4067 and matrix[1][2] == 3477
    assert matrix[1][5] == 4314 and matrix[5][1] == 4064
    assert result.scores == {1: 4, 2: 5, 3: 1, 4: 2, 5: 3, 6: 0}
    assert result.winners == {2}
