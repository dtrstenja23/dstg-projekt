# Social choice methods: 2009 Burlington mayoral election

Comparison of social choice methods (Borda count, Condorcet method and plurality/majority
voting) on real ranked-ballot data from the 2009 mayoral election in Burlington, Vermont.

## Data

| | |
|---|---|
| Source | [PrefLib dataset 00005 (Burlington Election Data)](https://preflib.github.io/PrefLib-Jekyll/dataset/00005) |
| File | `data/00005-00000002.toc` |
| Voters | 8,980 |
| Candidates | 6 |
| Distinct rankings | 384 |

Data: PrefLib (Mattei & Walsh, 2013), dataset contributed by J. O'Neill.

The `.toc` format (*Orders with Ties – Complete*) stores each distinct ranking once, prefixed
by the number of voters who cast it. Candidates inside `{...}` are tied; candidates a voter
did not rank were appended to the bottom of the ranking as one tied group.

```
840: 5,{1,2,3,4,6}     # 840 voters: Wright first, everyone else tied below
120: 1,2,4,3,5,6       # 120 voters: a complete strict ranking
```

Candidates: 1 Bob Kiss, 2 Andy Montroll, 3 James Simpson, 4 Dan Smith, 5 Kurt Wright,
6 Write-In (votes for write-in candidates).

Two small examples from the project wiki are stored in the same format:
`data/example-7-voters.toc` (4 candidates, 7 voters) and `data/condorcet-paradox.toc`
(3 candidates, 5 voters, no Condorcet winner).

## Project layout

```
data/            input data (PrefLib .toc file and two wiki examples)
social_choice/   Python package
  models.py      Profile (grouped preference profile), Result (winner set W(P))
                 and removing candidates from a profile
  loader.py      reads and validates a PrefLib .toc file
  plurality.py   plurality (relative majority) with an absolute-majority check
  borda.py       Borda count with two rules for tied candidates
  condorcet.py   pairwise comparison matrix and Condorcet winner
  majority_graph.py  majority graph, directed triangles and collective ranking
tests/           unit tests (pytest)
app.py           Streamlit application
```

## Setup

Tested with Python 3.14.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m pytest
```

## Running the app

```bash
streamlit run app.py
```

## Team

- David Trstenjak – implementation, data loading, methods, tests, visualisation
- David Šimičević – Condorcet method, graph and order theory, tactical voting, Arrow's theorem
- Jakov Marčan – mathematical model, Borda and majority methods, edge cases, interpretation
