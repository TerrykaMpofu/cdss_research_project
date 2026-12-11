"""Put the repo root on sys.path so notebooks can `import src`."""

from __future__ import annotations

import sys
from pathlib import Path


def ensure_repo_on_path() -> Path:
    here = Path(__file__).resolve()
    # src/utils/bootstrap.py → parents[2] is the repository root.
    root = here.parents[2]
    if str(root) not in sys.path:
        # insert(0) so this kit wins over a same-named package elsewhere.
        sys.path.insert(0, str(root))
    return root
