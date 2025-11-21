import streamlit as st
import pandas as pd

st.set_page_config(page_title="Isolatieberekening Armaflex", layout="wide")

st.title("Isolatieberekening – Armaflex luchtkanalen")

st.markdown(
    "Snelle inschatting van **isolatietijd** voor Armaflex op ronde en/of "
    "rechthoekige luchtkanalen."
)

# ------------------------------------------------------------
# Slider-ranges in minuten per m² per kanaaltype en complexiteit
# ------------------------------------------------------------
MIN_MAX_MINUTES = {
    "Rond": {
        "Laag": (18, 21),        # 0,30–0,35 uur
        "Gemiddeld": (21, 27),   # 0,35–0,45 uur
        "Hoog": (27, 36),        # 0,45–0,60 uur
        "Zeer hoog": (36, 54),   # 0,60–0,90 uur
    },
    "Rechthoekig": {
        "Laag": (21, 24),        # 0,35–0,40 uur
        "Gemiddeld": (24, 30),   # 0,40–0,50 uur
        "Hoog": (30, 42),        # 0,50–0,70 uur
        "Zeer hoog": (42, 60),   # 0,70–1,00 uur
    },
}

# Toeslag-opties
OPTIONAL_FACTORS = {
    "Strakke afwerking / zichtwerk (+10%)": 0.10,
    "Veel korte stukken / onderbrekingen (+15%)": 0.15,
    "Onervaren monteur / inleren (+20%)": 0.20,
    "Moeilijke bereikbaarheid / hoogte (+25%)": 0.25,
}


def calc_total_factor(selected_flags, extra_percent):
    factor = 1.0
    for label, is_on in selected_flags.items():
        if is_on:
            factor += OPTIONAL_FACTORS[label]
    if extra_percent > 0:
        factor += extra_percent / 100.0
    return factor


# ------------------------------------------------------------
# Kanaaltype selectie (bovenaan)
# ------------------------------------------------------------
st.markdown("---")
kanaal_mode = st.radio(
    "Kanaaltype:",
    options=["Rechthoekig", "Rond", "Beide"],
    index=0,
    horizontal=True,
)

show_recht = kanaal_mode in ("Rechthoekig", "Beide")
show_rond = kanaal_mode in ("Rond", "Beide")

# ------------------------------------------------------------
# Complexiteit + toeslagen
# ------------------------------------------------------------
col_top1, col_top2 = st.columns([2, 3])

with col_top1:
    st.subheader("Complexiteit")
    complexity = st.radio(
        "",
        options=["Laag", "Gemiddeld", "Hoog", "Zeer hoog"],
        index=0,   # standaard "Laag"
        horizontal=True,
    )

with col_top2:
    st.subheader("Toeslagen")
    c1, c2, c3, c4 = st.columns(4)
    flag_1 = c1.checkbox("Zichtwerk +10%")
    flag_2 = c2.checkbox("Korte stukken +15%")
    flag_3 = c3.checkbox("Inleren +20%")
    flag_4 = c4.checkbox("Bereikbaarheid +25%")

    selected_flags = {
        "Strakke afwerking / zichtwerk (+10%)": flag_1,
        "Veel korte stukken / onderbrekingen (+15%)": flag_2,
        "Onervaren monteur / inleren (+20%)": flag_3,
        "Moeilijke bereikbaarheid / hoogte (+25%)": flag_4,
    }

extra_percent = st.number_input(
    "Extra opslag (%) – optioneel",
    min_value=0.0,
    step=1.0,
    value=0.0,
)

total_factor = calc_total_factor(selected_flags, extra_percent)
st.markdown(f"**Totale factor (incl. toeslagen):** `x {total_factor:.2f}`")

# ------------------------------------------------------------
# Invoer m² + sliders
# ------------------------------------------------------------
st.markdown("---")
st.subheader("Invoer m² en minuten per m²")

input_cols = st.columns(2)

# Rechthoekig eerst (zoals je vroeg)
if show_recht:
    with input_cols[0]:
        st.markdown("#### Rechthoekig kanaal")
        m2_recht = st.number_input(
            "Totaal m² rechthoekig",
            min_value=0.0,
            step=1.0,
            value=0.0,
        )
        min_recht, max_recht = MIN_MAX_MINUTES["Rechthoekig"][complexity]
        # standaard op laagste waarde
        minutes_per_m2_recht = st.slider(
            f"Minuten per m² (rechthoekig) – {complexity}",
            min_value=float(min_recht),
            max_value=float(max_recht),
            value=float(min_recht),
            step=0.5,
        )
        time_per_m2_recht = minutes_per_m2_recht / 60.0
else:
    m2_recht = 0.0
    minutes_per_m2_recht = 0.0
    time_per_m2_recht = 0.0

if show_rond:
    with input_cols[1 if show_recht else 0]:
        st.markdown("#### Rond kanaal")
        m2_rond = st.number_input(
            "Totaal m² rond",
            min_value=0.0,
            step=1.0,
            value=0.0,
        )
        min_rond, max_rond = MIN_MAX_MINUTES["Rond"][complexity]
        minutes_per_m2_rond = st.slider(
            f"Minuten per m² (rond) – {complexity}",
            min_value=float(min_rond),
            max_value=float(max_rond),
            value=float(min_rond),
            step=0.5,
        )
        time_per_m2_rond = minutes_per_m2_rond / 60.0
else:
    m2_rond = 0.0
    minutes_per_m2_rond = 0.0
    time_per_m2_rond = 0.0

# ------------------------------------------------------------
# Resultaat
# ------------------------------------------------------------
st.markdown("---")
st.subheader("Resultaat")

if st.button("Bereken isolatie-uren"):
    rows = []

    if show_recht and m2_recht > 0:
        hours_recht = m2_recht * time_per_m2_recht * total_factor
        rows.append(
            {
                "Kanaaltype": "Rechthoekig",
                "Totaal m²": m2_recht,
                "Minuten per m²": round(minutes_per_m2_recht, 1),
                "Tijd (uur/m²)": round(time_per_m2_recht, 3),
                "Factor": round(total_factor, 2),
                "Uren isolatie": round(hours_recht, 2),
                "Minuten isolatie": round(hours_recht * 60, 1),
            }
        )

    if show_rond and m2_rond > 0:
        hours_rond = m2_rond * time_per_m2_rond * total_factor
        rows.append(
            {
                "Kanaaltype": "Rond",
                "Totaal m²": m2_rond,
                "Minuten per m²": round(minutes_per_m2_rond, 1),
                "Tijd (uur/m²)": round(time_per_m2_rond, 3),
                "Factor": round(total_factor, 2),
                "Uren isolatie": round(hours_rond, 2),
                "Minuten isolatie": round(hours_rond * 60, 1),
            }
        )

    if not rows:
        st.warning("Vul minimaal bij één zichtbaar kanaaltype een m² > 0 in.")
    else:
        df_result = pd.DataFrame(rows)

        total_m2 = sum(r["Totaal m²"] for r in rows)
        total_hours = sum(r["Uren isolatie"] for r in rows)

        st.dataframe(df_result, use_container_width=True)

        c1, c2 = st.columns(2)
        with c1:
            st.metric("Totaal m²", f"{total_m2:.2f} m²")
        with c2:
            st.metric(
                "Totaal uren isolatie",
                f"{total_hours:.2f} uur ({total_hours*60:.0f} min)",
            )

        st.download_button(
            "Download als CSV",
            data=df_result.to_csv(index=False).encode("utf-8"),
            file_name="isolatieberekening_armaflex.csv",
            mime="text/csv",
        )
else:
    st.info("Vul de gegevens in en klik op **Bereken isolatie-uren**.")
