import pytest

from social_choice.loader import check_header, check_profile, load_toc, parse_ranking
from social_choice.models import Profile

BURLINGTON = "data/00005-00000002.toc"


def test_parse_strict_ranking():
    assert parse_ranking("1,2,4,3,5,6") == [[1], [2], [4], [3], [5], [6]]


def test_parse_ranking_with_tie_at_bottom():
    assert parse_ranking("5,2,{1,3,4,6}") == [[5], [2], [1, 3, 4, 6]]


def test_parse_ranking_with_tie_at_top():
    assert parse_ranking("{5,6},4,2,3,1") == [[5, 6], [4], [2], [3], [1]]


def test_burlington_matches_header():
    profile = load_toc(BURLINGTON)
    assert (profile.m, profile.n, profile.k) == (6, 8980, 384)


def test_burlington_names_and_first_ranking():
    profile = load_toc(BURLINGTON)
    assert profile.candidates[1] == "Bob Kiss"
    assert profile.candidates[5] == "Kurt Wright"
    assert profile.rankings[0] == ([[5], [1, 2, 3, 4, 6]], 840)


def test_wiki_examples_load():
    seven = load_toc("data/example-7-voters.toc")
    assert (seven.m, seven.n, seven.k) == (4, 7, 3)
    paradox = load_toc("data/condorcet-paradox.toc")
    assert (paradox.m, paradox.n, paradox.k) == (3, 5, 3)
    assert paradox.rankings[0] == ([[1], [2], [3]], 2)


def test_missing_candidate_is_rejected():
    profile = Profile({1: "A", 2: "B"}, [([[1]], 3)])
    with pytest.raises(ValueError):
        check_profile(profile)


def test_wrong_voter_count_is_rejected():
    profile = Profile({1: "A", 2: "B"}, [([[1], [2]], 3)])
    header = {"NUMBER ALTERNATIVES": "2", "NUMBER VOTERS": "5", "NUMBER UNIQUE ORDERS": "1"}
    with pytest.raises(ValueError):
        check_header(profile, header)
