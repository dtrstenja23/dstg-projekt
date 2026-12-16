import streamlit as st

from social_choice.borda import borda
from social_choice.condorcet import condorcet, pairwise_matrix
from social_choice.loader import load_toc
from social_choice.majority_graph import collective_ranking, majority_graph, triangles
from social_choice.models import remove_candidates
from social_choice.plurality import plurality

DATASETS = {
    "Gradonačelnički izbori u Burlingtonu 2009.": "data/00005-00000002.toc",
    "Primjer sa 7 birača": "data/example-7-voters.toc",
    "Condorcetov paradoks (5 birača)": "data/condorcet-paradox.toc",
}

TIE_RULES = {
    "Prosjek bodova pozicija": "average",
    "Bodovi najlošije pozicije": "lowest",
}

def format_ranking(ranking, candidates):
    tiers = []
    for tier in ranking:
        names = [candidates[c] for c in tier]
        if len(names) == 1:
            tiers.append(names[0])
        else:
            tiers.append("{" + ", ".join(names) + "}")
    return " > ".join(tiers)

def percent(part, total):
    return f"{100 * part / total:.1f} %".replace(".", ",")

def score_chart(result, candidates, label):
    st.bar_chart(
        {
            "Kandidat": [candidates[c] for c in result.scores],
            label: list(result.scores.values()),
        },
        x="Kandidat",
        y=label,
        horizontal=True,
        sort="-" + label,
    )

def sorted_scores(result):
    return sorted(result.scores.items(), key=lambda item: item[1], reverse=True)

def winner_text(result, names):
    if not result.winners:
        return "nema pobjednika"
    return ", ".join(names[c] for c in result.winners)

def show_data(profile):
    col1, col2, col3 = st.columns(3)
    col1.metric("Birači", profile.n)
    col2.metric("Kandidati", profile.m)
    col3.metric("Različiti poretci", profile.k)

    st.subheader("Kandidati")
    st.dataframe(
        [{"Oznaka": c, "Ime": name} for c, name in profile.candidates.items()],
        hide_index=True,
    )

    st.subheader("Najčešći preferencijalni poretci")
    st.caption("Kandidati unutar vitičastih zagrada jednako su rangirani.")
    most_common = sorted(profile.rankings, key=lambda r: r[1], reverse=True)[:10]
    st.dataframe(
        [
            {"Broj birača": count, "Poredak": format_ranking(ranking, profile.candidates)}
            for ranking, count in most_common
        ],
        hide_index=True,
    )

def show_plurality(profile):
    result = plurality(profile)
    total = result.details["total"]

    score_chart(result, profile.candidates, "Glasovi")
    st.dataframe(
        [
            {
                "Kandidat": profile.candidates[c],
                "Prve preferencije": votes,
                "Udio": percent(votes, total),
            }
            for c, votes in sorted_scores(result)
        ],
        hide_index=True,
    )

    leaders = winner_text(result, profile.candidates)
    if len(result.winners) == 1:
        st.write(f"Pobjednik relativnom većinom: **{leaders}**")
    else:
        st.write(f"Izjednačeni po broju prvih preferencija: **{leaders}**")

    if result.details["absolute_majority"]:
        st.success("Pobjednik ima apsolutnu većinu.")
    else:
        st.warning(
            f"Nijedan kandidat nema apsolutnu većinu (potrebno je više od {total // 2} glasova)."
        )

    no_first_choice = total - sum(result.scores.values())
    st.caption(
        f"Listića bez jedinstvenog prvog izbora: {no_first_choice}. "
        "Ne daju glas nijednom kandidatu, ali se ubrajaju u ukupan broj glasova."
    )

def show_borda(profile, tie_rule):
    result = borda(profile, tie_rule)

    st.caption(
        f"Prvo mjesto nosi {profile.m - 1} bodova, svako sljedeće jedan bod manje, "
        "a posljednje 0 bodova."
    )
    if tie_rule == "average":
        st.caption(
            "Jednako rangirani kandidati dobivaju prosjek bodova pozicija koje dijele "
            "(npr. tri kandidata na posljednja tri mjesta dobivaju po (2 + 1 + 0) / 3 = 1 bod)."
        )
    else:
        st.caption(
            "Jednako rangirani kandidati dobivaju bodove najlošije pozicije koju dijele "
            "(npr. tri kandidata na posljednja tri mjesta dobivaju po 0 bodova)."
        )

    score_chart(result, profile.candidates, "Bodovi")
    st.dataframe(
        [
            {
                "Kandidat": profile.candidates[c],
                "Bodovi": f"{points:.1f}".replace(".", ","),
                "Prosjek po biraču": f"{points / profile.n:.2f}".replace(".", ","),
            }
            for c, points in sorted_scores(result)
        ],
        hide_index=True,
    )

    winners = winner_text(result, profile.candidates)
    if len(result.winners) == 1:
        st.write(f"Pobjednik Bordinom metodom: **{winners}**")
    else:
        st.write(f"Izjednačeni po broju bodova: **{winners}**")

def show_condorcet(profile):
    result = condorcet(profile)
    matrix = result.details["matrix"]
    names = profile.candidates

    st.caption(
        "Broj u retku a i stupcu b je broj birača koji preferiraju kandidata a "
        "ispred kandidata b. Kandidat a pobjeđuje b u paru ako je taj broj veći od "
        "broja u retku b i stupcu a."
    )
    rows = []
    for a in matrix:
        row = {"Kandidat": names[a]}
        for b in matrix:
            row[names[b]] = matrix[a][b]
        row["Pobjede u parovima"] = result.scores[a]
        rows.append(row)
    st.dataframe(rows, hide_index=True)

    if result.winners:
        winner = result.unique_winner
        st.write(f"Condorcetov pobjednik: **{names[winner]}**")
        st.caption(
            f"Kandidat {names[winner]} pobjeđuje svakog od ostalih {profile.m - 1} "
            "kandidata u međusobnoj usporedbi."
        )
    else:
        st.warning(
            "Condorcetov pobjednik ne postoji: nijedan kandidat ne pobjeđuje sve "
            "ostale u međusobnim usporedbama."
        )

def show_majority_graph(profile):
    names = profile.candidates
    candidates = list(names)
    edges = majority_graph(pairwise_matrix(profile))

    st.caption(
        "Vrhovi su kandidati, a brid a → b postoji ako a pobjeđuje b u međusobnoj "
        "usporedbi. Broj na bridu je razlika d(a, b), tj. za koliko je više birača "
        "preferiralo a ispred b nego obrnuto."
    )
    dot = ["digraph {"]
    for c in candidates:
        dot.append(f'  {c} [label="{names[c]}"]')
    for (a, b), d in edges.items():
        dot.append(f'  {a} -> {b} [label="{d}"]')
    dot.append("}")
    st.graphviz_chart("\n".join(dot))

    st.dataframe(
        [
            {
                "Kandidat": names[c],
                "Izlazni stupanj (pobjede)": sum(1 for a, b in edges if a == c),
                "Ulazni stupanj (porazi)": sum(1 for a, b in edges if b == c),
            }
            for c in candidates
        ],
        hide_index=True,
    )

    pairs = profile.m * (profile.m - 1) // 2
    if len(edges) == pairs:
        st.write(f"Graf je turnir: svaki par kandidata spojen je bridom (broj bridova: {pairs}).")
    else:
        st.write(
            f"Graf nije turnir (broj bridova: {len(edges)} od mogućih {pairs}) "
            "jer izjednačeni parovi nisu spojeni."
        )

    cycles = triangles(candidates, edges)
    if cycles:
        texts = []
        for a, b, c in cycles:
            texts.append(f"{names[a]} → {names[b]} → {names[c]} → {names[a]}")
        st.warning("Usmjereni trokuti (Condorcetov paradoks): " + "; ".join(texts))
    else:
        st.write("Graf nema usmjerenih trokuta.")

    ranking = collective_ranking(candidates, edges)
    if ranking is None:
        st.warning("Kolektivni poredak ne postoji jer graf sadrži ciklus.")
    else:
        st.write(f"Kolektivni poredak (topološko sortiranje): **{format_ranking(ranking, names)}**")

def show_comparison(profile):
    names = profile.candidates
    results = {
        "Većinska metoda": plurality(profile),
        "Bordina metoda (prosjek)": borda(profile, "average"),
        "Bordina metoda (najlošija pozicija)": borda(profile, "lowest"),
        "Condorcetova metoda": condorcet(profile),
    }

    st.subheader("Pobjednici")
    rows = []
    for method, result in results.items():
        text = winner_text(result, names)
        if result.method == "plurality" and not result.details["absolute_majority"]:
            text += " (bez apsolutne većine)"
        rows.append({"Metoda": method, "Pobjednik": text})
    st.dataframe(rows, hide_index=True)

    st.subheader("Rezultati po kandidatima")
    st.caption(
        "Većinska metoda: broj prvih preferencija. Bordina metoda: bodovi. "
        "Condorcetova metoda: broj pobjeda u parovima."
    )
    rows = []
    for c in names:
        row = {"Kandidat": names[c]}
        for method, result in results.items():
            row[method] = result.scores[c]
        rows.append(row)
    st.dataframe(rows, hide_index=True)

st.sidebar.header("Postavke")
dataset = st.sidebar.selectbox("Skup podataka", list(DATASETS))
full_profile = load_toc(DATASETS[dataset])
removed = st.sidebar.multiselect(
    "Isključi kandidate",
    list(full_profile.candidates),
    format_func=lambda c: full_profile.candidates[c],
)
tie_rule_label = st.sidebar.radio("Borda: jednako rangirani kandidati", list(TIE_RULES))
tie_rule = TIE_RULES[tie_rule_label]

st.title("Metode društvenog izbora")
st.write(f"Skup podataka: **{dataset}**")

if full_profile.m - len(removed) < 2:
    st.error("Moraju ostati barem dva kandidata.")
    st.stop()
if removed:
    st.info(
        "Isključeni kandidati: "
        + ", ".join(full_profile.candidates[c] for c in removed)
        + ". Uklonjeni su sa svih listića, pa se kandidati ispod njih pomiču prema gore."
    )
profile = remove_candidates(full_profile, set(removed))

data_tab, plurality_tab, borda_tab, condorcet_tab, graph_tab, comparison_tab = st.tabs(
    [
        "Podaci",
        "Većinska metoda",
        "Bordina metoda",
        "Condorcetova metoda",
        "Većinski graf",
        "Usporedba",
    ]
)

with data_tab:
    show_data(profile)
with plurality_tab:
    show_plurality(profile)
with borda_tab:
    show_borda(profile, tie_rule)
with condorcet_tab:
    show_condorcet(profile)
with graph_tab:
    show_majority_graph(profile)
with comparison_tab:
    show_comparison(profile)
