# Load the project configuration.
from src.utils.config import load_config

# Import the MIMIC loader that we just created.
from src.data.mimic import load_basic_mimic_tables


# Read config/config.yaml.
cfg = load_config()


# Load the three basic MIMIC-IV tables.
tables = load_basic_mimic_tables(cfg)


# Store each table in own variable.
patients = tables["patients"]
admissions = tables["admissions"]
icustays = tables["icustays"]


# Print the number of rows and columns in each table.
print("Patients shape:", patients.shape)
print("Admissions shape:", admissions.shape)
print("ICU stays shape:", icustays.shape)


# Print the column names.
print("\nPatients columns:")
print(patients.columns.tolist())


print("\nAdmissions columns:")
print(admissions.columns.tolist())


print("\nICU stay columns:")
print(icustays.columns.tolist())

print(icustays.dtypes)

print()

## Some Exploration
#How Many unique patients
print("Unique panties:", patients["subject_id"].nunique())

# How many hospital admissions
print("Hospital admissions:", admissions["hadm_id"].nunique())

#How many ICU stays
print("ICU stays:",icustays["stay_id"].nunique())

#Check whether ICU patients exist in the patient table
icu_subjects = set(icustays["subject_id"])
patient_subjects = set(patients["subject_id"])

missing_subjects = icu_subjects - patient_subjects

print("ICU patients missing from patients table:",len(missing_subjects))

# Check missing values
print("Number of missing patients: ",patients.isna().sum())