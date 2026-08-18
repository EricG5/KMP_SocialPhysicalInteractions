"""Rendering layer for the D2 model response (``notes/VISUALIZATION_PLAN.md``).

**This package fits nothing.**  It reads the Stage-0 prediction artifact
(``notes/d2/predictions/``, produced and gated by
:mod:`experiments.d2_predictions`) and draws it.  If a figure needs a prediction
that is not in the artifact, the fix is to re-export and re-gate, never to fit
inside a plotting function — a figure whose numbers are computed on the fly is a
figure whose numbers can drift from the frozen tables.

**These are diagnostics and produce no rows in any table.**  The corpus-fatigue
budget on D2 is spent; anything a figure suggests is hypothesis-generating and
becomes a result only by pre-registering a threshold and running a scorer.
"""
