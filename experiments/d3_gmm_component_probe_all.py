"""All-eight extension of the light probe; identical splits/grid, separate output.
64 held-out takes, 320 fits including controls. No other protocol change.
"""
from pathlib import Path
from unittest.mock import patch
import experiments.d3_gmm_component_probe as probe
from experiments.dataset_d3 import load_d3, SUBJECTS
OUT=Path('notes/d3/gmm_component_probe_all.json')

def main():
    # The re-cut driver patches this module's loader and output. Forward both
    # explicitly to the shared probe for the duration of this run only.
    with patch.multiple(probe,load_d3=load_d3,OUT=OUT,SUBJECTS=SUBJECTS,
            CHECKPOINT=Path('notes/d3/gmm_component_probe_all_checkpoint.json')):
        return probe.main()
