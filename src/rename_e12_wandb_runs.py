"""Move the two E12 runs in W&B from the working label E10 to E12 (internal check, finding 17, 6 Dec 2026).

Added by ekindenizozturk. The runs keep their IDs, so existing links (jb6uq580, pywulybo) still work;
only the group and the display names change. Nothing else in the runs is touched.

Usage (from the repository root, `.venv` active, after `wandb login`):
    python src/rename_e12_wandb_runs.py --dry-run
    python src/rename_e12_wandb_runs.py
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from chunky.tracking import ENTITY, PROJECT  # noqa: E402

RUNS = {"jb6uq580": "E12-final-r1", "pywulybo": "E12-dev-r1"}
GROUP = "E12-mvp-validation"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="show the changes, do not save them")
    args = parser.parse_args(argv)

    import wandb

    api = wandb.Api()
    for run_id, new_name in RUNS.items():
        run = api.run(f"{ENTITY}/{PROJECT}/{run_id}")
        print(f"{run_id}: name {run.name!r} -> {new_name!r}; group {run.group!r} -> {GROUP!r}")
        if not args.dry_run:
            run.name = new_name
            run.group = GROUP
            run.update()
    print("dry run: nothing saved" if args.dry_run else "saved")


if __name__ == "__main__":
    main()
