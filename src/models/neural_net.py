"""sklearn MLP so 'neural net' exists without PyTorch (Week 6 alternative).

Default train.py skips MLP: it is slow to converge on N≈450 and prints a
ConvergenceWarning that distracts from the primary vs comparator table.
Call build_mlp() from a notebook if you want the extra row.
"""

from __future__ import annotations

from typing import Any, Dict

from sklearn.neural_network import MLPClassifier


def build_mlp(cfg: Dict[str, Any]):
    nn = cfg.get("models", {}).get("neural_net", {})
    # Two small hidden layers: enough to be "a net", small enough for CPU lab time.
    hidden = tuple(nn.get("hidden_layers") or [32, 16])
    return MLPClassifier(
        hidden_layer_sizes=hidden,
        max_iter=int(nn.get("max_iter", 400)),
        learning_rate_init=float(nn.get("learning_rate", 0.001)),
        random_state=int(cfg.get("project", {}).get("random_seed", 42)),
<<<<<<< HEAD
    )
=======
    )
>>>>>>> origin/main
