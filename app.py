import streamlit as st

from social_choice.loader import load_toc
from social_choice.plurality import plurality

DATA = "data/00005-00000002.toc"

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

profile = load_toc(DATA)

st.title("Metode društvenog izbora: gradonačelnički izbori u Burlingtonu 2009.")

data_tab, plurality_tab = st.tabs(["Podaci", "Većinska metoda"])

with data_tab:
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

with plurality_tab:
    result = plurality(profile)
    total = result.details["total"]

    st.bar_chart(
        {
            "Kandidat": [profile.candidates[c] for c in result.scores],
            "Glasovi": list(result.scores.values()),
        },
        x="Kandidat",
        y="Glasovi",
        horizontal=True,
        sort="-Glasovi",
    )

    st.dataframe(
        [
            {
                "Kandidat": profile.candidates[c],
                "Prve preferencije": votes,
                "Udio": percent(votes, total),
            }
            for c, votes in sorted(result.scores.items(), key=lambda item: item[1], reverse=True)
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