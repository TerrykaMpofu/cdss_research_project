"""Teaching dictionaries for ICD-10 / CPT / RxNorm (syllabus reporting).

Challenge
---------
1. Fill SEPSIS_ICD10, CARDIO_ICD10, procedures, and RxNorm from
   docs/codes_inventory.md and config/config.yaml.
2. Why is this *not* a licensed terminology server? Say so in the comparison paper.
3. Create datasets/reference/drug_interactions.csv yourself and load it here.
   Cite the source. Nothing is shipped.
"""

from __future__ import annotations

from typing import Dict, List

SEPSIS_ICD10: List[str] = []  # TODO
CARDIO_ICD10: List[str] = []  # TODO
DRUG_INTERACTIONS: List[Dict[str, str]] = []  # TODO


def load_interaction_table(path=None):
    """Return list of {a, b, severity, note} dicts."""
    raise NotImplementedError("Load datasets/reference/drug_interactions.csv")
