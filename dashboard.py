"""Live demo dashboard.

Run with:   streamlit run dashboard.py
"""
from pathlib import Path
from base64 import b64encode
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
root = Path(__file__).parent
art = "data:image/png;base64," + b64encode((root / "valley.png").read_bytes()).decode()
st.html("<style>" + (root / "orchard.css").read_text().replace("DATA", art) + "</style>")
st.sidebar.title("Field controls")
scenario_key = st.sidebar.selectbox("Scenario", list(SCENARIOS),
                                    format_func=lambda k: SCENARIOS[k].name)
scenario = SCENARIOS[scenario_key]
st.sidebar.html(f'<div class="description">{scenario.description}</div>')
seed = st.sidebar.number_input("Random seed", 0, 999, 0)
show_trusting = st.sidebar.checkbox("Also show the sensor-trusting agent", value=False)
day = st.sidebar.slider("Day", 1, 30, 12)

systems = ["smart", "fixed"] + (["trusting"] if show_trusting else [])
data = {s: simulate(scenario_key, s, seed) for s in systems}
smart_df, smart_alerts = data["smart"]
fixed_df, _ = data["fixed"]

# ---------------- header ----------------

env = Environment(scenario, seed=seed)
supply = env.supply_on(day - 1)
pct = round(100 * supply / env.base_supply)
shortage = pct < 100
today_smart = smart_df[smart_df.day == day].set_index("farm")
today_fixed = fixed_df[fixed_df.day == day].set_index("farm")
flags = today_smart.flag.isin(["missing","suspect"]).sum()
st.html(f"""<div class="panorama"><p>{scenario.name} · Day {day} of 30</p>
<h1>Smart Irrigation<br>Decision Agent</h1></div>
<div class="band"><div>{"Reduced supply" if shortage else "Water available"}<b>{supply:.1f} mm</b></div>
<div>Allocated<b>{today_smart.given.sum():.1f} mm</b></div>
<div>Healthy farms<b>{6-int(today_smart.stressed.sum())} / 6</b></div>
<div>Sensor flags<b>{flags}</b></div></div>""")
cards = []
for i, farm in enumerate(FARMS):
    s, f = today_smart.loc[farm.name], today_fixed.loc[farm.name]
    reading = "Missing" if pd.isna(s.reading) else f"{s.reading:.1f} mm"
    issue = {"suspect":"Sensor suspect", "missing":"No reading"}.get(s.flag)
    warning = f'<div class="issue">{issue} · Using estimate</div>' if issue else ""
    cards.append(f"""<section class="plot {'bad' if issue else ''}">
    <header><div class="crop" style="background-position:{[5,50,94][i%3]}% {43 if i<3 else 86}%"></div>
    <div><small>{farm.name}</small><strong>{farm.crop}</strong></div></header>
    <div class="dose"><div>Smart agent<b>{s.given:.1f} mm</b></div><div>Fixed schedule<b>{f.given:.1f} mm</b></div></div>
    <div class="reading"><span>Sensor {reading}</span><span>Estimate {s.estimate:.1f} mm</span></div>
    <div class="condition"><span>Smart · {'Stressed' if s.stressed else 'Healthy'}</span><span>Fixed · {'Stressed' if f.stressed else 'Healthy'}</span></div>
    {warning}</section>""")
st.html('<div class="orchard">' + ''.join(cards) + '</div>')

# ---------------- details ----------------
tab1, tab2, tab3, tab4 = st.tabs(["Farm history", "Results for this run", "Agent alerts", "Report results"])

with tab1:
    farm_name = st.selectbox("Farm", [f.name for f in FARMS], index=2)
    spec = next(f for f in FARMS if f.name == farm_name)
    chart = pd.DataFrame({"Day": range(1, 31)}).set_index("Day")
    for sys_key, (df, _) in data.items():
        rows = df[df.farm == farm_name].set_index("day")
        chart[f"{rows.system.iloc[0]} (real moisture)"] = rows.end
    chart["Agent estimate"] = smart_df[smart_df.farm == farm_name].set_index("day").estimate
    chart["Sensor reading"] = smart_df[smart_df.farm == farm_name].set_index("day").reading
    chart["Actual start moisture"] = smart_df[smart_df.farm == farm_name].set_index("day").start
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


@st.cache_data
def report_results():
    rows = []
    for case in SCENARIOS.values():
        for system in ("fixed", "trusting", "smart"):
            for trial in range(20):
                records, _ = run(case, system, trial)
                rows.append({"Scenario": case.name, "Strategy": records[0]["system"],
                             **summarize(records, case)})
    return pd.DataFrame(rows).groupby(["Scenario", "Strategy"], sort=False).mean().round(1)


with tab4:
    st.subheader("Five scenarios across 300 runs")
    st.caption("Each strategy faces the same 20 seeds (0–19) for 30 days. Sidebar controls apply to the single-run views.")
    report = report_results().rename(columns={
        "needs_met_pct": "Farm-days above or at stress level (%)",
        "stressed_farm_days": "Stressed farm-days",
        "water_used_mm": "Water used (mm)",
        "water_wasted_mm": "Water wasted (mm)",
        "needs_met_during_problem_pct": "Needs met during problem (%)",
    })
    st.markdown("**All problems combined**")
    st.dataframe(report.loc[SCENARIOS["combined"].name])
    for metric in report.columns:
        st.markdown(f"**{metric}**")
        values = report[metric].unstack().reindex([c.name for c in SCENARIOS.values()]).dropna(how="all")
        st.bar_chart(values, stack=False, color=["#687288", "#d67532", "#10745b"])
    st.download_button("Download report results", report.to_csv(), "experiment-results.csv", "text/csv")

