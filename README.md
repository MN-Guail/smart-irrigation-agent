# Smart Irrigation Decision Agent

CS3081 Artificial Intelligence, Effat College of Engineering, Fall 2026
Instructor: Dr Naila Marir
Group: [X], Section: [1 / 2]

## Links

- GitHub: https://github.com/MN-Guail/smart-irrigation-agent
- Video (5 minutes maximum): https://drive.google.com/file/d/1a6HDPlfapDn4tVxp4Z8xFSm8KRInccVY/view?usp=sharing

## About the project

[2-3 sentences: What is the problem? Which AI method did you use?]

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
| Mohammed Guail | S24108974 | [work] |
| Ali Ahmed | S24109004 | [work] |
| Abdulrahman Al Shalhoub | S24109270 | [work] |
| Hamed Almehdhar | S24109392 | [work] |
| Faisal Al Sahli | S24109633 | [work] |
