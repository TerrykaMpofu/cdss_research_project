"""6-hour window features → RF; optional LSTM if torch is installed.

Week 6 snapshot models ignore this module. Hourly vitals are still *generated*
into SQLite so Week 9–10 can attach a sequence without regenerating the cohort.
Do not implement fit_timeseries until that lab.
"""


def fit_timeseries(patients, timeseries, cfg):
    raise NotImplementedError("Week 9–10: sequence / windowed features. Not Week 6.")
