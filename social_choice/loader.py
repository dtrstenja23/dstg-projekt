import re

from .models import Profile, Ranking


# "5,2,{1,3,4,6}" -> [[5], [2], [1, 3, 4, 6]]
def parse_ranking(text: str) -> Ranking:
    ranking = []
    for part in re.findall(r"\{[^}]*\}|\d+", text):
        ranking.append([int(c) for c in part.strip("{}").split(",")])
    return ranking


def load_toc(path: str) -> Profile:
    candidates = {}
    header = {}
    rankings = []

    with open(path, encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue
            if line.startswith("# ALTERNATIVE NAME"):
                key, name = line.split(":", 1)
                candidates[int(key.split()[-1])] = name.strip()
            elif line.startswith("#"):
                key, value = line[1:].split(":", 1)
                header[key.strip()] = value.strip()
            else:
                count, ranking = line.split(":", 1)
                rankings.append((parse_ranking(ranking), int(count)))

    profile = Profile(candidates, rankings)
    check_profile(profile)
    check_header(profile, header)
    return profile


def check_profile(profile: Profile) -> None:
    for ranking, _ in profile.rankings:
        listed = []
        for tier in ranking:
            listed += tier
        if sorted(listed) != sorted(profile.candidates):
            raise ValueError(f"Ranking {ranking} must list every candidate exactly once")


def check_header(profile: Profile, header: dict[str, str]) -> None:
    expected = {
        "NUMBER ALTERNATIVES": profile.m,
        "NUMBER VOTERS": profile.n,
        "NUMBER UNIQUE ORDERS": profile.k,
    }
    for key, value in expected.items():
        if int(header[key]) != value:
            raise ValueError(f"{key}: header says {header[key]}, file contains {value}")
