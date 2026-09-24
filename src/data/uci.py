"""Public UCI tables — calibrate synthetic means. Not default training rows.

Challenge: if you *do* train on UCI Heart, how would you prevent leakage into
the synthetic CardioGuard label that was itself calibrated from those means?
"""

def load_uci_summaries(cfg):
    raise NotImplementedError("Download or fallback stats for heart / diabetes / etc.")
