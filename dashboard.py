"""Live demo dashboard.

Run with:   streamlit run dashboard.py
"""
import pandas as pd
import streamlit as st

from irrigation_sim.config import FARMS
from irrigation_sim.environment import Environment
from irrigation_sim.scenarios import SCENARIOS
from irrigation_sim.simulation import run, summarize

st.set_page_config(page_title="Smart Irrigation Decision Agent", page_icon="💧", layout="wide")


@st.cache_data
def simulate(scenario_key, system, seed):
    records, alerts = run(SCENARIOS[scenario_key], system, seed)
    return pd.DataFrame(records), alerts


# ---------------- sidebar ----------------
st.sidebar.title("💧 Controls")
scenario_key = st.sidebar.selectbox("Scenario", list(SCENARIOS),
                                    format_func=lambda k: SCENARIOS[k].name)
scenario = SCENARIOS[scenario_key]
st.sidebar.caption(scenario.description)
seed = st.sidebar.number_input("Random seed (same seed = same days)", 0, 999, 0)
show_trusting = st.sidebar.checkbox("Also show the sensor-trusting agent", value=False)
day = st.sidebar.slider("Day", 1, 30, 12)

systems = ["smart", "fixed"] + (["trusting"] if show_trusting else [])
data = {s: simulate(scenario_key, s, seed) for s in systems}
smart_df, smart_alerts = data["smart"]
fixed_df, _ = data["fixed"]

# ---------------- header ----------------
st.title("Smart Irrigation Decision Agent")
env = Environment(scenario, seed=seed)
supply = env.supply_on(day - 1)
pct = round(100 * supply / env.base_supply)
shortage = pct < 100
c1, c2, c3 = st.columns(3)
c1.metric("Day", f"{day} / 30")
c2.metric("Water available today", f"{supply:.1f} mm", f"{pct - 100}% vs normal" if shortage else None)
c3.metric("Mode", "SHORTAGE" if shortage else "Normal")

# ---------------- farm cards ----------------
today_smart = smart_df[smart_df.day == day].set_index("farm")
today_fixed = fixed_df[fixed_df.day == day].set_index("farm")
cols = st.columns(3)
for i, farm in enumerate(FARMS):
    s, f = today_smart.loc[farm.name], today_fixed.loc[farm.name]
    with cols[i % 3].container(border=True):
        st.markdown(f"**{farm.name}** · {farm.crop}")
        reading = "no data" if pd.isna(s.reading) else f"{s.reading:.1f} mm"
        st.caption(f"Sensor says: {reading} · Agent believes: {s.estimate:.1f} mm · "
                   f"Real (hidden): {s.start:.1f} mm")
        a, b = st.columns(2)
        a.metric("Smart agent gives", f"{s.given:.1f} mm")
        b.metric("Fixed schedule gives", f"{f.given:.1f} mm")
        if s.flag == "suspect":
            st.warning("Sensor suspect: using the agent's own estimate")
        elif s.flag == "missing":
            st.info("No reading today: using the agent's own estimate")
        status = []
        status.append("🔴 Smart: stressed" if s.stressed else "🟢 Smart: OK")
        status.append("🔴 Fixed: stressed" if f.stressed else "🟢 Fixed: OK")
        st.caption(" · ".join(status) + " (end of day)")

# ---------------- details ----------------
tab1, tab2, tab3 = st.tabs(["Farm history", "Results for this run", "Agent alerts"])

with tab1:
    farm_name = st.selectbox("Farm", [f.name for f in FARMS], index=2)
    spec = next(f for f in FARMS if f.name == farm_name)
    chart = pd.DataFrame({"Day": range(1, 31)}).set_index("Day")
    for sys_key, (df, _) in data.items():
        rows = df[df.farm == farm_name].set_index("day")
        chart[f"{rows.system.iloc[0]} (real moisture)"] = rows.end
    chart["Sensor reading"] = smart_df[smart_df.farm == farm_name].set_index("day").reading
    chart["Stress line"] = spec.min_ok
    st.line_chart(chart)
    st.caption("Below the stress line the crop is not getting enough water.")

with tab2:
    table = []
    for sys_key, (df, _) in data.items():
        table.append({"System": df.system.iloc[0], **summarize(df.to_dict("records"), scenario)})
    st.dataframe(pd.DataFrame(table).rename(columns={
        "water_used_mm": "Water used (mm)", "needs_met_pct": "Needs met (%)",
        "water_wasted_mm": "Water wasted (mm)", "stressed_farm_days": "Stressed farm-days",
        "needs_met_during_problem_pct": "Needs met during problem (%)"}),
        hide_index=True)

with tab3:
    shown = [a for a in smart_alerts if int(a.split(":")[0].replace("Day ", "")) <= day]
    if shown:
        for a in shown:
            st.write("⚠️ " + a)
    else:
        st.write("No alerts up to this day.")
