import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

st.set_page_config(page_title="Doprava v ČR – silnice vs. železnice", layout="wide")

DATA_DIR = "data"


@st.cache_data
def load_data():
    tons = pd.read_csv(f"{DATA_DIR}/freight_tons.csv").sort_values("year")
    tkm = pd.read_csv(f"{DATA_DIR}/freight_tkm.csv").sort_values("year")
    pax = pd.read_csv(f"{DATA_DIR}/passengers_millions.csv").sort_values("year")
    pkm = pd.read_csv(f"{DATA_DIR}/passenger_km.csv").sort_values("year")
    return tons, tkm, pax, pkm


def road_rail_share(df):
    out = df[["year"]].copy()
    base = df["road"] + df["rail"]
    out["road_share"] = df["road"] / base * 100
    out["rail_share"] = df["rail"] / base * 100
    return out


def yoy(df, col):
    return (df.set_index("year")[col].pct_change() * 100).round(1)


def style(fig, height=420, y_title=None, x_title=None):
    fig.update_layout(
        height=height,
        template="plotly_white",
        font=dict(size=14),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        margin=dict(t=60, l=10, r=10, b=10),
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(showgrid=True, gridcolor="rgba(0,0,0,0.08)")
    if y_title:
        fig.update_yaxes(title_text=y_title)
    if x_title:
        fig.update_xaxes(title_text=x_title)
    return fig


ROAD_COLOR = "#E45756"
RAIL_COLOR = "#4C78A8"

tons, tkm, pax, pkm = load_data()

st.title("Doprava v ČR – silnice vs. železnice")
st.caption(
    "Zdroj: Ročenka dopravy (Ministerstvo dopravy / ČSÚ, sydos.cz), "
    "ročníky 2007, 2013, 2019 a 2025. Nákladní doprava 2000–2025, osobní doprava 2005–2025 "
    "(s mezerami v letech, kdy souhrnné tabulky nebyly publikovány)."
)

with st.expander("Poznámka k roku 2020 (silniční nákladní doprava)"):
    st.markdown(
        "Mezi 2019 a 2020 vidíš skok v přepravním výkonu (tkm) o cca 44 % i přes pokles "
        "přepravených tun o ~9 %. Podle vyhodnocovací zprávy MD (*Koncepce nákladní dopravy "
        "2024–2035*) šlo primárně o reálný posun struktury přepravy – kvůli covidu poklesly "
        "hlavně kratší/domácí přepravy, zatímco dálkové a mezinárodní trasy zůstaly zachované, "
        "takže vzrostla průměrná přepravní vzdálenost na tunu. Zpráva MD ovšem u dopravců "
        "registrovaných v ČR uvádí nárůst výkonu jen o ~10 %, což neodpovídá skoku v souhrnné "
        "tabulce Ročenky (~44 %) – možným vysvětlením je odlišný rozsah dat, ale není to "
        "oficiálně potvrzené."
    )

col1, col2, col3, col4 = st.columns(4)
col1.metric("Náklad 2025 (tis. t)", f"{tons.iloc[-1]['total']:,.0f}".replace(",", " "))
col2.metric("Výkon 2025 (mil. tkm)", f"{tkm.iloc[-1]['total']:,.0f}".replace(",", " "))
col3.metric("Cestující 2025 (mil.)", f"{pax.iloc[-1]['total']:,.1f}".replace(",", " "))
col4.metric("Oskm 2025 (mil.)", f"{pkm.iloc[-1]['total']:,.1f}".replace(",", " "))

st.header("1. Podíl silnice vs. železnice v čase")
tons_share = road_rail_share(tons)
tkm_share = road_rail_share(tkm)

fig1 = make_subplots(rows=1, cols=2, subplot_titles=("Podíl na tunách", "Podíl na tunokilometrech"),
                      horizontal_spacing=0.1)
for col, name, color in [("road_share", "Silnice", ROAD_COLOR), ("rail_share", "Železnice", RAIL_COLOR)]:
    fig1.add_trace(go.Scatter(x=tons_share["year"], y=tons_share[col], name=name, legendgroup=name,
                               mode="lines+markers", line=dict(color=color, width=3),
                               marker=dict(size=5)), row=1, col=1)
    fig1.add_trace(go.Scatter(x=tkm_share["year"], y=tkm_share[col], name=name, legendgroup=name,
                               mode="lines+markers", line=dict(color=color, width=3),
                               marker=dict(size=5), showlegend=False), row=1, col=2)
fig1.update_yaxes(range=[0, 100], ticksuffix="%")
style(fig1)
st.plotly_chart(fig1, use_container_width=True)

st.header("2. Absolutní objemy nákladní dopravy podle druhu")
fig2 = make_subplots(rows=1, cols=2, subplot_titles=("Přeprava věcí (tis. tun)", "Přepravní výkon (mil. tkm)"),
                      horizontal_spacing=0.1)
for col, name, color in [("rail", "Železnice", RAIL_COLOR), ("road", "Silnice", ROAD_COLOR)]:
    fig2.add_trace(go.Scatter(x=tons["year"], y=tons[col], name=name, legendgroup=name,
                               mode="lines+markers", line=dict(color=color, width=3),
                               marker=dict(size=5)), row=1, col=1)
    fig2.add_trace(go.Scatter(x=tkm["year"], y=tkm[col], name=name, legendgroup=name,
                               mode="lines+markers", line=dict(color=color, width=3),
                               marker=dict(size=5), showlegend=False), row=1, col=2)
fig2.add_vrect(x0=2019.5, x1=2020.5, fillcolor="gray", opacity=0.15, line_width=0,
               annotation_text="posun struktury (covid)", annotation_position="top left", row=1, col=2)
style(fig2)
st.plotly_chart(fig2, use_container_width=True)

st.header("3. Vývoj počtu cestujících podle druhu dopravy")
st.caption(
    "Rozděleno na dva grafy podle řádu velikosti (MHD a auto v tisících mil. osob, "
    "vlak a autobus v řádu stovek) – ve společném grafu by menší druhy dopravy splynuly s osou."
)
LABELS = {"rail": "Železnice", "bus": "Autobus", "urban": "MHD", "individual_car": "Individuální auto"}
COLORS = {"rail": "#4C78A8", "bus": "#F58518", "urban": "#54A24B", "individual_car": "#B279A2"}

c1, c2 = st.columns(2)

fig3a = go.Figure()
for m in ["urban", "individual_car"]:
    fig3a.add_trace(go.Scatter(x=pax["year"], y=pax[m], name=LABELS[m], mode="lines+markers",
                                line=dict(color=COLORS[m], width=3), marker=dict(size=5)))
fig3a.add_vrect(x0=2019.5, x1=2021.5, fillcolor="gray", opacity=0.15, line_width=0)
style(fig3a, height=380, y_title="mil. osob")
fig3a.update_layout(title=dict(text="MHD a individuální auto", font=dict(size=15)))
c1.plotly_chart(fig3a, use_container_width=True)

fig3b = go.Figure()
for m in ["rail", "bus"]:
    fig3b.add_trace(go.Scatter(x=pax["year"], y=pax[m], name=LABELS[m], mode="lines+markers",
                                line=dict(color=COLORS[m], width=3), marker=dict(size=5)))
fig3b.add_vrect(x0=2019.5, x1=2021.5, fillcolor="gray", opacity=0.15, line_width=0)
style(fig3b, height=380, y_title="mil. osob")
fig3b.update_layout(title=dict(text="Železnice a autobus", font=dict(size=15)))
c2.plotly_chart(fig3b, use_container_width=True)
st.caption("Šedý pás = covidové roky 2020–2021.")

st.subheader("Veřejná vs. individuální doprava (podíl na výkonu v oskm)")
pkm_share = pkm[["year"]].copy()
base = pkm["public_total"] + pkm["individual_car"]
pkm_share["public_share"] = pkm["public_total"] / base * 100
pkm_share["individual_share"] = pkm["individual_car"] / base * 100
fig4 = go.Figure()
fig4.add_trace(go.Scatter(x=pkm_share["year"], y=pkm_share["individual_share"], name="Individuální auto",
                           mode="lines", stackgroup="one", line=dict(color="#B279A2", width=0.5)))
fig4.add_trace(go.Scatter(x=pkm_share["year"], y=pkm_share["public_share"], name="Veřejná doprava",
                           mode="lines", stackgroup="one", line=dict(color=RAIL_COLOR, width=0.5)))
fig4.update_yaxes(range=[0, 100], ticksuffix="%")
style(fig4, height=380)
st.plotly_chart(fig4, use_container_width=True)

st.header("4. Meziroční změny (YoY)")
st.caption("U let s mezerou v datové řadě (např. 2007→2009) jde o víceletou změnu, ne čistě meziroční.")
yoy_summary = pd.DataFrame({
    "Tuny celkem": yoy(tons, "total"),
    "Tkm celkem": yoy(tkm, "total"),
    "Cestující celkem": yoy(pax, "total"),
    "Oskm celkem": yoy(pkm, "total"),
})
st.dataframe(yoy_summary, use_container_width=True)

fig5 = make_subplots(rows=2, cols=2, subplot_titles=list(yoy_summary.columns), vertical_spacing=0.15,
                      horizontal_spacing=0.08)
positions = [(1, 1), (1, 2), (2, 1), (2, 2)]
for (row, col_pos), metric in zip(positions, yoy_summary.columns):
    values = yoy_summary[metric]
    bar_colors = ["#54A24B" if v >= 0 else "#E45756" for v in values]
    fig5.add_trace(
        go.Bar(x=values.index, y=values, marker_color=bar_colors, showlegend=False,
               hovertemplate="%{x}: %{y:.1f}%<extra></extra>"),
        row=row, col=col_pos,
    )
    fig5.update_yaxes(ticksuffix="%", row=row, col=col_pos, showgrid=True, gridcolor="rgba(0,0,0,0.08)")
    fig5.update_xaxes(showgrid=False, row=row, col=col_pos)
fig5.update_layout(height=520, template="plotly_white", font=dict(size=13), margin=dict(t=50, l=10, r=10, b=10))
st.plotly_chart(fig5, use_container_width=True)
st.caption("Zeleně = meziroční růst, červeně = pokles.")

st.header("5. Souhrnný přehled (poslední dostupný rok vs. výchozí rok)")


def summarize(df, cols, first_year=None):
    first_year = first_year or df["year"].min()
    last_year = df["year"].max()
    row0 = df[df["year"] == first_year].iloc[0]
    row1 = df[df["year"] == last_year].iloc[0]
    data = {c: [row0[c], row1[c], (row1[c] / row0[c] - 1) * 100] for c in cols}
    return pd.DataFrame(data, index=[f"{first_year}", f"{last_year}", "změna %"]).round(1)


st.subheader("Nákladní doprava – tuny (tis. t)")
st.dataframe(summarize(tons, ["total", "rail", "road"]), use_container_width=True)

st.subheader("Nákladní doprava – výkon (mil. tkm)")
st.dataframe(summarize(tkm, ["total", "rail", "road"]), use_container_width=True)

st.subheader("Osobní doprava – cestující (mil. osob), od 2005")
st.dataframe(summarize(pax, ["total", "rail", "bus", "urban", "individual_car"]), use_container_width=True)
