# Smart Irrigation Decision Agent

CS3081 Artificial Intelligence, Effat College of Engineering, Fall 2026
Instructor: Dr Naila Marir
Group: Mohammed Guail, Ali Ahmed, Abdulrahman Al Shalhoub, Hamed Almehdhar, Faisal Al Sahli · Section: 1

## Links

- GitHub: https://github.com/MN-Guail/smart-irrigation-agent
- Video (5 minutes maximum): https://drive.google.com/file/d/1sfZdw-oDf5DoWSLfnAiG7anTZjPHJwWB/view?usp=sharing

## About the project

Six farms share one limited daily water supply, and their soil-moisture sensors can get stuck, report impossible values or go silent. Our rule-based agent predicts each farm's moisture, rejects readings that disagree with the prediction by more than 10 mm, raises an alert after three suspect days, and then splits the water with a max–min allocation that never exceeds the supply and serves the farms closest to stress first. Over 5 scenarios × 20 runs, it kept 100% of farm-days above the stress level, compared with 94.1% for a fixed schedule and 66.0% for an agent that trusts its sensors when all problems occur together.

## How to install

```bash
pip install -r requirements.txt
```

## How to run the demo

```bash
streamlit run dashboard.py
```

You should see: a dashboard in the browser with six simulated farms, the water each farm gets that day, and warnings when a sensor reading is not trusted. Choose a scenario in the sidebar (for example "Faulty sensor" or "Water shortage") and move the day slider.

To reproduce every number in the report:

```bash
python run_experiments.py      # writes results/summary.csv and the charts
python -m pytest -q            # 6 tests: supply limit, no waste, fault detection
```

## Libraries

pandas, matplotlib, streamlit, pytest (all listed in requirements.txt). Python 3.10 or newer.

## Team

| Name | Student ID | What she or he did |
|---|---|---|
| Mohammed Guail | S24108974 | Agent rules and water split, tests (`agents.py`, `tests/test_agent.py`) |
| Ali Ahmed | S24109004 | Simulated farms, sensors and fault scenarios (`environment.py`, `scenarios.py`) |
| Abdulrahman Al Shalhoub | S24109270 | Dashboard and experiments (`dashboard.py`, `run_experiments.py`) |
| Hamed Almehdhar | S24109392 | Agent design (rules, constraints) and architecture figure |
| Faisal Al Sahli | S24109633 | Problem statement, literature review and poster |


## Demo tips

Run the commands above from the main folder of the GitHub repository. For slide 4, use seed 0 and day 12, then switch from Normal to Faulty sensor and compare Farm C. The Report results tab runs all 300 trials, whatever the sidebar is set to. The `screenshots` folder in the repository has dashboard captures for Normal and Faulty sensor (day 12, seed 0) and the coverage and water-waste graphs from Report results.
