"""Deployment runtime for the D2 KMP — the ONLY code that runs online.

**This package is authored here and VENDORED into the ROS2 package.**  It is the
one part of this workspace that is meant to leave it, so it obeys three rules
that nothing else here does:

1. **numpy + scipy only.**  No imports from ``experiments/``, ``eval/``,
   ``frames/`` or ``kmp_core/`` — the node must not carry the analysis stack.
2. **Predict only, never fit.**  Fitting stays in :mod:`experiments.d2_export_model`,
   on the LOSO folds, versioned here.  A model fitted on the lab machine is not
   the model in the paper.
3. **Causal by construction, with the non-causal path kept explicitly for
   gating.**  The offline featurizer differentiates with a *centred*
   ``np.gradient``; a live node cannot.  Both are implemented, the centred one
   exists so the port can be proven equivalent to the frozen cache, and the
   difference between them is measured rather than assumed.

The vendored copy is checked by sha256 (``VENDOR_SHA`` in the ROS2 package's
test), so a silent divergence between the two trees fails a test rather than
producing plausible numbers.
"""

from .model_io import RuntimeModel, load_model, save_model          # noqa: F401
from .knn_model_io import (KnnModel, load_knn_model,                # noqa: F401
                           save_knn_model)
from .knn_predict import K_DEPLOY, KnnRuntime                       # noqa: F401
from .pipeline import Command, KmpPipeline, State                    # noqa: F401
from .predict import KMPRuntime                                      # noqa: F401
from .features import (CausalClosingSpeed, CommitFrame, GateLatch,   # noqa: F401
                       TAU, to_base)

__all__ = ["RuntimeModel", "load_model", "save_model", "KMPRuntime",
           "KnnModel", "load_knn_model", "save_knn_model",
           "KnnRuntime", "K_DEPLOY",
           "KmpPipeline", "Command", "State",
           "CausalClosingSpeed", "CommitFrame", "GateLatch", "TAU", "to_base"]
