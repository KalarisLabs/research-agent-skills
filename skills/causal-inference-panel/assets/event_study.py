# Event-study template. NOT run in CI; check pyfixest/diff-diff docs (references/facts.yaml) for current signatures first.
# Goal: write es.csv with columns event_time,coef,se (reference period: se 0) for scripts/pretrend_check.py.
import sys

import pandas as pd

try:
    import pyfixest as pf  # noqa: F401
except ImportError:
    sys.exit("pyfixest not installed: uv pip install pyfixest (needs Python >= 3.11)")

data = pd.read_csv(sys.argv[1])
# Adapt: call pf.event_study(...) or diff_diff.CallawaySantAnna(...) with your unit/time/cohort columns,
# then collect event_time, coef, se into a DataFrame `es` and save:
# es.to_csv("es.csv", index=False)
raise SystemExit("edit this template: fill in the estimator call from the package documentation")
