"""MIMIC-IV Clinical Database Demo only (no credentialing). Map to canonical columns.

Do not download full MIMIC-IV.
"""

def download_mimic_demo(cfg):
    raise NotImplementedError("Optional; fail soft if PhysioNet is unreachable")


def map_mimic_to_canonical(cfg):
    raise NotImplementedError("Same columns as synthetic patients")
