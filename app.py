import streamlit as st
import pandas as pd
import altair as alt

# ---------------------------
# CARGA DE DATOS
# ---------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("stats_semana_completa.csv")
    df["Semana_num"] = df["Semana"].str.extract(r"(\d+)").astype(int)
    return df

df = load_data()

st.title("Dashboard ofensivo LMP - Equipos por semana")

# ---------------------------
# SIDEBAR: FILTROS PRINCIPALES
# ---------------------------
st.sidebar.header("Filtros")

equipos = sorted(df["Equipo"].unique())
equipo_sel = st.sidebar.selectbox("Equipo principal", options=equipos)

# Data del equipo seleccionado (todas las semanas)
df_equipo = df[df["Equipo"] == equipo_sel].sort_values("Semana_num").copy()
df_equipo["Semana_label"] = "Semana " + df_equipo["Semana_num"].astype(str)

# Selector de estadística a mostrar
st.sidebar.subheader("📊 Selecciona la estadística a mostrar")

opcion_stat = st.sidebar.selectbox(
    "Gráfica:",
    [
        "Ninguna",
        "AVG por semana",
        "R/G por semana",
        "R/G vs Liga",
        "Comparación entre equipos"
        # Nota: "AVG vs Liga" lo manejamos como AVG con toggle adentro
    ]
)

# Selectores extra SOLO si se elige comparación entre equipos
equipo_sel_1 = None
equipo_sel_2 = None
if opcion_stat == "Comparación entre equipos":
    equipos_sin_liga = sorted([e for e in df["Equipo"].unique() if e != "Promedio Liga"])
    equipo_sel_1 = st.sidebar.selectbox("Equipo 1", equipos_sin_liga, key="equipo1_comp")
    equipo_sel_2 = st.sidebar.selectbox("Equipo 2", equipos_sin_liga, key="equipo2_comp")

# ---------------------------
# SECCIÓN: RESUMEN GENERAL DEL EQUIPO
# ---------------------------
st.subheader(f"Resumen general - {equipo_sel} (todas las semanas)")

df_team_total = df[df["Equipo"] == equipo_sel].copy()

if df_team_total.empty:
    st.warning("No hay datos para ese equipo.")
else:
    df_team_total = df_team_total.sort_values("Semana_num")
    row = df_team_total.iloc[-1]   # última semana = acumulado total

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("R/G", f"{row['R/G']:.2f}")
    col2.metric("AVG", f"{row['AVG']:.3f}")
    col3.metric("OBP", f"{row['OBP']:.3f}")
    col4.metric("OPS", f"{row['OPS']:.3f}")

    col5, col6, col7, col8 = st.columns(4)
    col5.metric("HR", int(row["HR"]))
    col6.metric("2B", int(row["2B"]))
    col7.metric("R", int(row["R"]))
    col8.metric("RBI", int(row["RBI"]))

    col9, col10, col11, col12 = st.columns(4)
    col9.metric("SB", int(row["SB"]))
    col10.metric("CS", int(row["CS"]))
    col11.metric("BB", int(row["BB"]))
    col12.metric("SO", int(row["SO"]))

# ===========================
#     SECCIONES POR STAT
# ===========================

# ---------------------------
# AVG POR SEMANA (con toggle de liga)
# ---------------------------
if not df_equipo.empty and opcion_stat == "AVG por semana":

    with st.expander("📈 AVG por semana", expanded=True):

        st.write(f"Equipo seleccionado: **{equipo_sel}**")

        show_liga_local = st.checkbox(
            "Mostrar Promedio de Liga",
            value=False,
            key="avg_liga_toggle"
        )

        df_team = df_equipo.copy()
        df_team["Grupo"] = equipo_sel

        if show_liga_local and "Promedio Liga" in df["Equipo"].values:
            df_liga = df[df["Equipo"] == "Promedio Liga"].sort_values("Semana_num").copy()
            df_liga["Semana_label"] = "Semana " + df_liga["Semana_num"].astype(str)
            df_liga["Grupo"] = "Promedio Liga"

            df_plot = pd.concat([
                df_team[["Semana_label", "Semana_num", "AVG", "Grupo"]],
                df_liga[["Semana_label", "Semana_num", "AVG", "Grupo"]]
            ])
        else:
            df_plot = df_team[["Semana_label", "Semana_num", "AVG", "Grupo"]]

        base_avg = (
            alt.Chart(df_plot)
            .encode(
                x=alt.X("Semana_label:N", title="Semana"),
                y=alt.Y(
                    "AVG:Q",
                    title="AVG",
                    scale=alt.Scale(domain=[0.15, 0.35])
                ),
                color=alt.Color("Grupo:N", title=""),
                tooltip=["Grupo", "Semana_label", "AVG"]
            )
        )

        line_avg = base_avg.mark_line(point=True)

        labels_avg = base_avg.mark_text(
            align='center',
            baseline='bottom',
            dy=-10,
            fontSize=12
        ).encode(text=alt.Text("AVG:Q", format=".3f"))

        chart_avg = (line_avg + labels_avg).properties(width=800, height=400)

        st.altair_chart(chart_avg, use_container_width=True)

# ---------------------------
# R/G POR SEMANA
# ---------------------------
if not df_equipo.empty and opcion_stat == "R/G por semana":

    with st.expander("📉 R/G por semana", expanded=True):

        max_rg = df_equipo["R/G"].max() if not df_equipo["R/G"].empty else 6

        line_rg = (
            alt.Chart(df_equipo)
            .mark_line(point=True)
            .encode(
                x=alt.X("Semana_label:N", title="Semana"),
                y=alt.Y(
                    "R/G:Q",
                    title="Carreras por juego (R/G)",
                    scale=alt.Scale(domain=[2.5, max_rg + 0.5])
                ),
                tooltip=["Semana_label", "R/G"]
            )
        )

        labels_rg = (
            alt.Chart(df_equipo)
            .mark_text(
                align='center',
                baseline='bottom',
                dy=-10,
                fontSize=12
            )
            .encode(
                x="Semana_label:N",
                y="R/G:Q",
                text=alt.Text("R/G:Q", format=".2f")
            )
        )

        chart_rg = (line_rg + labels_rg).properties(width=800, height=400)
        st.altair_chart(chart_rg, use_container_width=True)

# ---------------------------
# COMPARATIVO R/G VS PROMEDIO LIGA
# ---------------------------
if opcion_stat == "R/G vs Liga" and "Promedio Liga" in df["Equipo"].values:

    st.subheader(f"R/G {equipo_sel} vs Promedio Liga")

    df_team = df[df["Equipo"] == equipo_sel].sort_values("Semana_num").copy()
    df_liga = df[df["Equipo"] == "Promedio Liga"].sort_values("Semana_num").copy()

    df_team["Semana_label"] = "Semana " + df_team["Semana_num"].astype(str)
    df_liga["Semana_label"] = "Semana " + df_liga["Semana_num"].astype(str)

    df_comp_rg = pd.concat([
        df_team[["Semana_label", "Semana_num", "R/G"]].assign(Grupo=equipo_sel),
        df_liga[["Semana_label", "Semana_num", "R/G"]].assign(Grupo="Promedio Liga")
    ])

    max_rg_comp = df_comp_rg["R/G"].max() if not df_comp_rg["R/G"].empty else 6

    base_rg = alt.Chart(df_comp_rg).encode(
        x=alt.X("Semana_label:N", title="Semana"),
        y=alt.Y(
            "R/G:Q",
            title="Carreras por Juego (R/G)",
            scale=alt.Scale(domain=[2.5, max_rg_comp + 0.5])
        ),
        color=alt.Color("Grupo:N", title=""),
        tooltip=["Grupo", "Semana_label", "R/G"]
    )

    line_rg_comp = base_rg.mark_line(point=True)

    labels_rg_comp = base_rg.mark_text(
        align='center',
        baseline='bottom',
        dy=-10,
        fontSize=11
    ).encode(
        text=alt.Text("R/G:Q", format=".2f")
    )

    chart_rg_comp = (line_rg_comp + labels_rg_comp).properties(width=800, height=400)
    st.altair_chart(chart_rg_comp, use_container_width=True)

# ---------------------------
# COMPARACIÓN ENTRE DOS EQUIPOS (AVG)
# ---------------------------
if opcion_stat == "Comparación entre equipos":

    st.subheader("Comparación AVG entre dos equipos")

    if equipo_sel_1 and equipo_sel_2 and equipo_sel_1 != equipo_sel_2:
        df_e1 = df[df["Equipo"] == equipo_sel_1].sort_values("Semana_num").copy()
        df_e2 = df[df["Equipo"] == equipo_sel_2].sort_values("Semana_num").copy()

        df_e1["Semana_label"] = "Semana " + df_e1["Semana_num"].astype(str)
        df_e2["Semana_label"] = "Semana " + df_e2["Semana_num"].astype(str)

        df_comp2 = pd.concat([
            df_e1[["Semana_label", "Semana_num", "AVG"]].assign(Grupo=equipo_sel_1),
            df_e2[["Semana_label", "Semana_num", "AVG"]].assign(Grupo=equipo_sel_2)
        ])

        base2 = alt.Chart(df_comp2).encode(
            x=alt.X("Semana_label:N", title="Semana"),
            y=alt.Y("AVG:Q", title="AVG", scale=alt.Scale(domain=[0.15, 0.35])),
            color=alt.Color("Grupo:N"),
            tooltip=["Grupo", "Semana_label", "AVG"]
        )

        line2 = base2.mark_line(point=True)
        labels2 = base2.mark_text(
            align='center', baseline='bottom', dy=-10, fontSize=11
        ).encode(text=alt.Text("AVG:Q", format=".3f"))

        chart_avg_comp2 = (line2 + labels2).properties(width=800, height=400)
        st.altair_chart(chart_avg_comp2, use_container_width=True)

    else:
        st.info("Selecciona dos equipos distintos en el panel lateral para comparar.")


