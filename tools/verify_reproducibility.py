"""Rerun the notebook in a clean folder and compare the results with the committed ones.

Usage (from the repository root):
    python tools/verify_reproducibility.py [--workdir rerun]

The script
1. checks that every CSV in inputs/ is identical to the table embedded in the notebook;
2. runs the notebook from an empty folder (it never overwrites env501_results/);
3. requires every QA check of the rerun to pass;
4. compares each table with the committed one: byte-identical, or numerically equal
   within a relative tolerance of 1e-9 (last-digit floating-point noise between machines);
5. reports figures whose files differ, which is expected across operating systems and fonts.

It exits with status 1 if an input copy, a QA check or a table does not match.
"""
import argparse
import hashlib
import re
import shutil
import sys
from pathlib import Path

import nbformat
import numpy as np
import pandas as pd
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "ENV501_Austria_Croatia_MFA_Final.ipynb"
COMMITTED = ROOT / "env501_results"
INPUTS = ROOT / "inputs"
# Files whose content records the software environment rather than the science.
ENVIRONMENT_FILES = {"runtime.json", "manifest.csv"}
RTOL = 1e-9


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_inputs(notebook):
    """Each '# Input table · name' block must equal inputs/name.csv byte for byte."""
    pattern = re.compile(r'# Input table · (.+?)\n.*?StringIO\("""\n(.*?)"""\)', re.S)
    problems, found = [], 0
    for cell in notebook.cells:
        for name, text in pattern.findall(cell.source):
            found += 1
            path = INPUTS / (name.replace(" ", "_") + ".csv")
            if not path.is_file():
                problems.append(f"missing {path.relative_to(ROOT)}")
            elif path.read_text(encoding="utf-8") != text:
                problems.append(f"{path.relative_to(ROOT)} differs from the notebook")
    return found, problems


def tables_equal(a, b):
    """Same shape, columns and text cells; numbers equal within RTOL."""
    left, right = pd.read_csv(a), pd.read_csv(b)
    if left.shape != right.shape or list(left.columns) != list(right.columns):
        return False
    for column in left.columns:
        x, y = left[column], right[column]
        if pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y):
            if not np.allclose(x.to_numpy(float), y.to_numpy(float), rtol=RTOL, atol=1e-12, equal_nan=True):
                return False
        elif not x.astype(str).equals(y.astype(str)):
            return False
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--workdir", default="rerun", help="empty folder for the rerun (default: rerun)")
    args = parser.parse_args()

    notebook = nbformat.read(NOTEBOOK, as_version=4)
    found, problems = check_inputs(notebook)
    print(f"Input tables: {found} embedded, {found - len(problems)} identical to inputs/.")
    for problem in problems:
        print(f"  FAIL  {problem}")

    workdir = (ROOT / args.workdir).resolve()
    if workdir.exists():
        shutil.rmtree(workdir)
    workdir.mkdir(parents=True)
    print(f"Running the notebook in {workdir} ...")
    NotebookClient(notebook, timeout=1800, kernel_name="python3",
                   resources={"metadata": {"path": str(workdir)}}).execute()
    nbformat.write(notebook, workdir / NOTEBOOK.name)
    rerun = workdir / "env501_results"

    qa = pd.read_csv(rerun / "tables" / "qa_report.csv")
    failed_qa = qa[qa.Status.ne("PASS")]
    print(f"QA checks: {len(qa) - len(failed_qa)} of {len(qa)} pass.")
    for row in failed_qa.itertuples():
        print(f"  FAIL  {row.Check}: {row.Result}")

    committed = {p.relative_to(COMMITTED) for p in COMMITTED.rglob("*") if p.is_file()}
    produced = {p.relative_to(rerun) for p in rerun.rglob("*") if p.is_file()}
    missing, extra = sorted(committed - produced), sorted(produced - committed)
    identical, close, different, figures_changed = [], [], [], []
    for rel in sorted(committed & produced):
        if rel.name in ENVIRONMENT_FILES:
            continue
        old, new = COMMITTED / rel, rerun / rel
        if sha(old) == sha(new):
            identical.append(rel)
        elif rel.suffix == ".csv" and tables_equal(old, new):
            close.append(rel)
        elif rel.suffix == ".png":
            figures_changed.append(rel)
        else:
            different.append(rel)

    print(f"Results: {len(identical)} files byte-identical, {len(close)} tables equal within "
          f"relative tolerance {RTOL:g}, {len(different)} different.")
    for rel in different:
        print(f"  FAIL  {rel} differs from the committed version")
    for rel in missing:
        print(f"  FAIL  {rel} was not produced")
    for rel in extra:
        print(f"  NOTE  {rel} is new (not committed yet)")
    for rel in figures_changed:
        print(f"  NOTE  {rel}: image file differs (fonts or renderer); inspect it if the data changed")

    ok = not problems and failed_qa.empty and not different and not missing
    print("Reproduction OK." if ok else "Reproduction FAILED.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
