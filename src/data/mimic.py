"""Map **full MIMIC-IV** (credentialed PhysioNet download) to the canonical schema.

Students add the data under datasets/mimic-iv/. This repo ships no MIMIC files.
See docs/guides/datasets_and_mimic_iv.md.

Challenge: list the hosp/icu tables you need before you write a single join.
"""

"""
Functions for loading MIMIC-IV data.

During development, this project uses the MIMIC-IV Demo dataset.
Later, the same code can be used with the full MIMIC-IV dataset
by changing the mimic_dir path in config/config.yaml.

The first tables we load are:

1. patients.csv.gz
2. admissions.csv.gz
3. icustays.csv.gz

These tables allow us to understand the relationship between
patients, hospital admissions, and ICU stays before we begin
working with larger event tables such as chartevents.
"""

from pathlib import Path
import pandas as pd
from src.utils.config import resolve_path


def ensure_mimic_available(cfg):
    """Raise a clear error if datasets/mimic-iv is missing; do not download credentials here."""
    """
    Check that the configured MIMIC-IV directory exists.

    Parameters
    cfg : dict
        Project configuration loaded from config/config.yaml.

    Returns
    Path
        Path to the configured MIMIC-IV directory.

    Raises
    FileNotFoundError
        If the configured MIMIC-IV (demo for now) directory does not exist.
    """

    # Read the mimic_dir setting from config/config.yaml.
    # resolve_path() converts the relative path into a complete path
    # based on the root directory of the project.
    mimic_dir = resolve_path(cfg, "mimic_dir")
    if not mimic_dir.exists():
        raise FileNotFoundError(
            f"MIMIC -IV directory was not found: {mimic_dir}\n"
            "check paths.mimic_dir in config/config.yaml"
        )
    
    # we need the following two files
    # hosp = hospital-wide-dta
    #icu = ICU-specific data
    hosp_dir = mimic_dir/"hosp"
    icu_dir = mimic_dir/"icu"

    #make sure the hospital directory exists.
    if not hosp_dir.exists():
        raise FileNotFoundError(
            f"Hospital data repository was not found: {hosp_dir}"
        )
    # make sure the ICU directory exists.
    if not icu_dir.exists():
        raise FileNotFoundError(
            f"ICU data directory was not found: {icu_dir}"
        )

    # If all checks pass, return the MIMIC directory.
    return mimic_dir

def load_basic_mimic_tables(cfg):
    """
    Load the three core MIMIC-IV tables needed to begin building
    the ICU cohort.

    The tables are:

    patients.csv.gz
        Contains patient-level demographic information.

    admissions.csv.gz
        Contains hospital admission information.

    icustays.csv.gz
        Contains ICU stay information.

    Parameters
    cfg : dict
        Project configuration.

    Returns
    dict
        Dictionary containing three pandas DataFrames:
        patients, admissions, and icustays.
    """

    # First make sure the MIMIC dataset is available.
    mimic_dir = ensure_mimic_available(cfg)

    # Create paths to the two MIMIC modules.
    hosp_dir = mimic_dir / "hosp"
    icu_dir = mimic_dir / "icu"

    # Create the complete path to each file.
    patients_path = hosp_dir / "patients.csv.gz"
    admissions_path = hosp_dir / "admissions.csv.gz"
    icustays_path = icu_dir / "icustays.csv.gz"

    # Check that each required file exists before trying to load it.
    required_files = [patients_path, admissions_path,icustays_path,]

    for file_path in required_files:
        if not file_path.exists():
            raise FileNotFoundError(
                f"Required MIMIC-IV file was not found: {file_path}"
            )

    # Load patient-level information.
    # NO need to unzip the file first, pandas can read .csv.gz files directly.
    patients = pd.read_csv(patients_path)

    # Load hospital admission information.
    admissions = pd.read_csv(admissions_path)

    # Load ICU stay information.
    icustays = pd.read_csv(icustays_path)

    # Return all three DataFrames inside a dictionary.
    # This allows us to access them later using:
    # tables["patients"]
    # tables["admissions"]
    # tables["icustays"]
    return {
        "patients": patients,
        "admissions": admissions,
        "icustays": icustays,
    }

def map_mimic_to_canonical(cfg):
    """Return a DataFrame with docs/canonical_schema.md columns + provenance ids."""
    raise NotImplementedError
