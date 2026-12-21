"""
Team 39 · Underwater drones · client: Fincantieri

One command reproduces every table and figure of the project, on TIP:

    python run_all.py                 # notebooks 00 to 06, in order
    python run_all.py --from 3        # from Step 3 on (after changing a weight in config/step3.yaml, for instance)
    python run_all.py --only 5 6      # only Steps 5 and 6

Each notebook is run from top to bottom in its own kernel, as with "Restart Kernel and Run All Cells", and saved
with its outputs. Later steps read the extracts saved by earlier ones in data/: when an extract is already there
the notebook reads it and queries PATSTAT only for what is missing, so a rerun starts from the cleaned extracts.
Notebooks 05 and 06 make no PATSTAT query. The tables go to outputs/tables/ and the figures to outputs/figures/.

The run stops at the first cell that fails and names the notebook; the notebooks already run are kept.
"""

import argparse
import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

ROOT = Path(__file__).resolve().parent
NOTEBOOKS = sorted((ROOT / "notebooks").glob("0[0-6]_*.ipynb"))   # 00_step0 ... 06_step6, in this order
TIMEOUT = None                                                       # no limit per cell: some PATSTAT queries are long


def step_of(path):
    "Step number of a notebook: 03_step3_present_score.ipynb -> 3."
    return int(path.name[:2])


def run(path):
    "Run one notebook in place, from the notebooks/ folder, and save it with its outputs."
    nb = nbformat.read(path, as_version=4)
    client = NotebookClient(nb, timeout=TIMEOUT, kernel_name="python3",
                            resources={"metadata": {"path": str(path.parent)}})
    try:
        client.execute()
    finally:
        nbformat.write(nb, path)          # saved also on failure, so the error is visible in the notebook


def main():
    parser = argparse.ArgumentParser(description="Run the notebooks of the project in order.")
    parser.add_argument("--from", dest="start", type=int, default=0, help="first step to run (0-6)")
    parser.add_argument("--only", type=int, nargs="+", help="run only these steps")
    args = parser.parse_args()

    selected = [p for p in NOTEBOOKS if (step_of(p) in args.only if args.only else step_of(p) >= args.start)]
    if not selected:
        sys.exit("No notebook selected.")
    for path in selected:
        print(f"Running {path.name} ...", flush=True)
        t0 = time.time()
        try:
            run(path)
        except CellExecutionError as error:
            sys.exit(f"Stopped: {path.name} failed (the error is saved in the notebook).\n{str(error)[:2000]}")
        print(f"  done in {time.time() - t0:.0f} s", flush=True)
    print("All done: tables in outputs/tables/, figures in outputs/figures/.")


if __name__ == "__main__":
    main()
