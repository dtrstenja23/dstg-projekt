import streamlit as st

from social_choice.borda import borda
from social_choice.loader import load_toc
from social_choice.plurality import plurality

DATA = "data/00005-00000002.toc"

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

    leaders = ", ".join(profile.candidates[c] for c in result.winners)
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

    winners = ", ".join(profile.candidates[c] for c in result.winners)
    if len(result.winners) == 1:
        st.write(f"Pobjednik Bordinom metodom: **{winners}**")
    else:
        st.write(f"Izjednačeni po broju bodova: **{winners}**")

profile = load_toc(DATA)

st.sidebar.header("Postavke")
tie_rule_label = st.sidebar.radio("Borda: jednako rangirani kandidati", list(TIE_RULES))
tie_rule = TIE_RULES[tie_rule_label]

st.title("Metode društvenog izbora: gradonačelnički izbori u Burlingtonu 2009.")

data_tab, plurality_tab, borda_tab = st.tabs(["Podaci", "Većinska metoda", "Bordina metoda"])

with data_tab:
    show_data(profile)
with plurality_tab:
    show_plurality(profile)
with borda_tab:
    show_borda(profile, tie_rule)
