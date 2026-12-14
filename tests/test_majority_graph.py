from social_choice.condorcet import pairwise_matrix
from social_choice.loader import load_toc
from social_choice.majority_graph import collective_ranking, majority_graph, triangles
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
    edges = majority_graph(pairwise_matrix(profile))
    assert edges == {(B, A): 1, (B, C): 3, (B, D): 7, (C, A): 1, (C, D): 7, (D, A): 1}
    assert triangles([A, B, C, D], edges) == []
    assert collective_ranking([A, B, C, D], edges) == [[B], [C], [D], [A]]

def test_paradox_is_a_triangle():
    profile = Profile(
        {A: "A", B: "B", C: "C"},
        [
            ([[A], [B], [C]], 1),
            ([[B], [C], [A]], 1),
            ([[C], [A], [B]], 1),
        ],
    )
    edges = majority_graph(pairwise_matrix(profile))
    assert edges == {(A, B): 1, (B, C): 1, (C, A): 1}
    assert triangles([A, B, C], edges) == [(A, B, C)]
    assert collective_ranking([A, B, C], edges) is None

def test_equal_pair_has_no_edge():
    profile = Profile(
        {A: "A", B: "B", C: "C"},
        [([[A], [B], [C]], 1), ([[B], [A], [C]], 1)],
    )
    edges = majority_graph(pairwise_matrix(profile))
    assert edges == {(A, C): 2, (B, C): 2}
    assert collective_ranking([A, B, C], edges) == [[A, B], [C]]

def test_burlington():
    profile = load_toc(BURLINGTON)
    candidates = list(profile.candidates)
    edges = majority_graph(pairwise_matrix(profile))
    assert len(edges) == 15
    assert edges[(2, 1)] == 4067 - 3477
    assert triangles(candidates, edges) == []
    assert collective_ranking(candidates, edges) == [[2], [1], [5], [4], [3], [6]]
