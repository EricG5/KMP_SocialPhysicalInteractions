# Third-party references (not tracked in this repo)

## `robInfLib-matlab/` — KMP algorithm spec and port-validation oracle

Upstream, read-only. Deliberately **not** vendored and **not** a submodule: it is a
citation plus one data file, it is not modified here, and the validated Python port
lives in `kmp_core/`.

```
git clone https://github.com/yanlongtu/robInfLib-matlab.git
git -C robInfLib-matlab checkout c665336ec94fb84609a65950ede5d503bbead70b
```

Clone it at the **repo root**, under exactly that folder name — one script resolves a
path into it:

- `experiments/validate_letter_g.py:32` reads `robInfLib-matlab/2Dletters/G.mat`
  (the letter-G oracle that gates the KMP port; see `kmp_development.md` Stage 0).

What is referenced from it:

| Use | Files |
|---|---|
| KMP algorithm spec that was ported | `fcts/kmp_estimateMatrix_mean.m`, `fcts/kmp_pred_mean.m`, `fcts/*_mean_var.m`, GMM/GMR |
| Port-validation oracle (letter-G) | `demo_KMP01.m`, runnable via the octave-jupyter notebooks |
| Oracle input data | `2Dletters/G.mat` |

Everything else in this workspace runs without the clone present.

## `intprim_py3/` and `learning_from_demo/` — sibling workspaces

Referenced in `kmp_development.md`'s reuse table (eBIP metric definitions,
`interaction_origin` construction, `read_rosbag.py`). They live in their own
workspaces and are consumed by copy, never symlinked in — see the workspace-boundary
rule in `CLAUDE.md`.
