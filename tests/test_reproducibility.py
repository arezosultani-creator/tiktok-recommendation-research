"""Rerun the analyses and check that they match the saved results."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]


def run_copy(tmp_path, folder_name, script_name):
    """Copy one study folder into a temp folder and run its script there,
    so the saved results in the repo are never overwritten."""
    work = tmp_path / folder_name
    shutil.copytree(ROOT / folder_name, work)
    saved = work / "saved_results"
    shutil.move(work / "results", saved)
    subprocess.run([sys.executable, str(work / script_name)], check=True,
                   capture_output=True, env={**os.environ, "MPLBACKEND": "Agg"})
    return work


def test_part_a_matches_saved_results(tmp_path):
    work = run_copy(tmp_path, "part-a-controlled-experiment", "part_a_analysis.py")
    new = pd.read_excel(work / "results" / "Part_A_Results.xlsx")
    old = pd.read_excel(work / "saved_results" / "Part_A_Results.xlsx")
    assert len(new) == 24
    pd.testing.assert_frame_equal(new, old)


def test_part_a_follow_is_significant_in_five_of_six():
    table = pd.read_excel(
        ROOT / "part-a-controlled-experiment" / "results" / "Part_A_Results.xlsx")
    follow = table[table["Interaction"] == "follow"]
    assert (follow["Significance"] == "Significant").sum() == 5


@pytest.mark.skipif(
    not (ROOT / "part-b-study1-engagement" / "data" / "trending.json").exists(),
    reason="Study 1 data not downloaded (see README)")
def test_study1_matches_saved_results(tmp_path):
    work = run_copy(tmp_path, "part-b-study1-engagement", "clean_study1.py")
    for name in ["study1_correlation.csv", "study1_tests.csv"]:
        new = pd.read_csv(work / "results" / name)
        old = pd.read_csv(work / "saved_results" / name)
        pd.testing.assert_frame_equal(new, old)
