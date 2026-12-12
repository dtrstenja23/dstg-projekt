import re
from pathlib import Path

from .models import Profile, Ranking


# "5,2,{1,3,4,6}" -> [[5], [2], [1, 3, 4, 6]]
def parse_ranking(text: str) -> Ranking:
    ranking = []
    for part in re.findall(r"\{[^}]*\}|\d+", text):
        ranking.append([int(c) for c in part.strip("{}").split(",")])
    return ranking


def load_toc(path: str | Path) -> Profile:
    candidates = {}
    header = {}
    rankings = []

    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("# ALTERNATIVE NAME"):
            number, name = line.removeprefix("# ALTERNATIVE NAME").split(":", 1)
            candidates[int(number)] = name.strip()
        elif line.startswith("#"):
            key, _, value = line.removeprefix("#").partition(":")
            header[key.strip()] = value.strip()
        elif line.strip():
            count, ranking = line.split(":", 1)
            rankings.append((parse_ranking(ranking), int(count)))

    profile = Profile(candidates, rankings)
    check_profile(profile)
    check_header(profile, header)
    return profile


def check_profile(profile: Profile) -> None:
    for ranking, count in profile.rankings:
        listed = sorted(c for tier in ranking for c in tier)
        if listed != sorted(profile.candidates):
            raise ValueError(f"Ranking {ranking} must list every candidate exactly once")
        if count < 1:
            raise ValueError(f"Ranking {ranking} has count {count}, expected at least 1")


def check_header(profile: Profile, header: dict[str, str]) -> None:
    expected = {
        "NUMBER ALTERNATIVES": profile.m,
        "NUMBER VOTERS": profile.n,
        "NUMBER UNIQUE ORDERS": profile.k,
    }
    for key, value in expected.items():
        if int(header[key]) != value:
            raise ValueError(f"{key}: header says {header[key]}, file contains {value}")
