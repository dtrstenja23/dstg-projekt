from pathlib import Path

import pytest

from social_choice.loader import load_toc, parse_ranking

BURLINGTON = Path(__file__).parent.parent / "data" / "00005-00000002.toc"

HEADER = """\
# NUMBER ALTERNATIVES: 2
# NUMBER VOTERS: {voters}
# NUMBER UNIQUE ORDERS: 1
# ALTERNATIVE NAME 1: A
# ALTERNATIVE NAME 2: B
"""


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
    assert profile.name(1) == "Bob Kiss"
    assert profile.name(5) == "Kurt Wright"
    assert profile.rankings[0] == ([[5], [1, 2, 3, 4, 6]], 840)


def test_wrong_voter_count_is_rejected(tmp_path):
    file = tmp_path / "bad.toc"
    file.write_text(HEADER.format(voters=5) + "3: 1,2\n")
    with pytest.raises(ValueError, match="NUMBER VOTERS"):
        load_toc(file)


def test_missing_candidate_is_rejected(tmp_path):
    file = tmp_path / "bad.toc"
    file.write_text(HEADER.format(voters=3) + "3: 1\n")
    with pytest.raises(ValueError, match="every candidate"):
        load_toc(file)
