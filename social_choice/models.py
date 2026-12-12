from dataclasses import dataclass, field

Candidate = int

# [[1], [2], [3, 4]] means 1 > 2 > 3 = 4
Ranking = list[list[Candidate]]

@dataclass(frozen=True)
class Profile:
    candidates: dict[Candidate, str]
    rankings: list[tuple[Ranking, int]]

    @property
    def m(self) -> int:
        return len(self.candidates)

    @property
    def n(self) -> int:
        return sum(w for _, w in self.rankings)

    @property
    def k(self) -> int:
        return len(self.rankings)

    def name(self, c: Candidate) -> str:
        return self.candidates[c]


@dataclass
class Result:
    method: str
    # W(P): empty = no winner, several = tie
    winners: frozenset[Candidate]
    scores: dict[Candidate, float] = field(default_factory=dict)
    details: dict = field(default_factory=dict)

    @property
    def unique_winner(self) -> Candidate | None:
        if len(self.winners) == 1:
            return list(self.winners)[0]
        return None
