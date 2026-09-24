"""download_all + build_cohort → datasets/processed/patients_canonical.csv"""

def download_all(cfg):
    raise NotImplementedError


def build_cohort(cfg):
    raise NotImplementedError


def load_processed(cfg):
    raise NotImplementedError("Read patients_canonical.csv and vitals_timeseries.csv")
