"""ACC/AHA 2013 Pooled Cohort Equations (Goff 2014).

Challenge: patients outside Black/White derivation groups need a caveat.
Clip age to 40–79. Return a probability in (0, 1), not 0/1 or NaN.
"""

def pce_risk(row) -> dict:
    raise NotImplementedError("Return {probability, equation, caveat}")
