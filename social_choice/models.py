from dataclasses import dataclass

# [[1], [2], [3, 4]] means 1 > 2 > 3 = 4
Ranking = list[list[int]]

@dataclass(frozen=True)
class Profile:
    candidates: dict[int, str]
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


@dataclass
class Result:
    method: str
    # W(P): empty = no winner, several = tie
    winners: set[int]
    scores: dict[int, float]
    details: dict

    @property
    def unique_winner(self) -> int | None:
        if len(self.winners) == 1:
            return list(self.winners)[0]
        return None
