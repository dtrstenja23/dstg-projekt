from social_choice.loader import load_toc
from social_choice.models import Profile, remove_candidates

BURLINGTON = "data/00005-00000002.toc"

A, B, C = 1, 2, 3

def test_removed_candidate_disappears_from_rankings():
    profile = Profile({A: "A", B: "B", C: "C"}, [([[A], [B, C]], 2), ([[C], [A], [B]], 1)])
    reduced = remove_candidates(profile, {C})
    assert reduced.candidates == {A: "A", B: "B"}
    assert reduced.rankings == [([[A], [B]], 3)]

def test_empty_tier_is_dropped():
    profile = Profile({A: "A", B: "B", C: "C"}, [([[C], [A, B]], 1)])
    reduced = remove_candidates(profile, {C})
    assert reduced.rankings == [([[A, B]], 1)]

def test_burlington_without_write_in():
    profile = load_toc(BURLINGTON)
    reduced = remove_candidates(profile, {6})
    assert reduced.m == 5
    assert reduced.n == profile.n
    assert reduced.k == 186
