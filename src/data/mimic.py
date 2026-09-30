"""Map **full MIMIC-IV** (credentialed PhysioNet download) to the canonical schema.

Students add the data under datasets/mimic-iv/. This repo ships no MIMIC files.
See docs/guides/datasets_and_mimic_iv.md.

Challenge: list the hosp/icu tables you need before you write a single join.
"""

def ensure_mimic_available(cfg):
    """Raise a clear error if datasets/mimic-iv is missing; do not download credentials here."""
    raise NotImplementedError


def map_mimic_to_canonical(cfg):
    """Return a DataFrame with docs/canonical_schema.md columns + provenance ids."""
    raise NotImplementedError
