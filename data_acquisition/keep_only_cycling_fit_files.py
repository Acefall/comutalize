"""
Filter a folder of Garmin .fit files to find (and optionally copy)
only cycling activity files.

Usage:
    python filter_cycling_fits.py <input_dir>
"""

import argparse
import shutil
import sys
from pathlib import Path
from fitparse import FitFile
from pprint import pprint

def is_cycling_activity(fit_path: Path) -> bool:
    try:
        fit = FitFile(str(fit_path))
        file_id = next(fit.get_messages("file_id"), None)
        if not file_id or file_id.get_value("type") != "activity":
            return False
        session = next(fit.get_messages("session"), None)
        return bool(session and session.get_value("sport") == "cycling")
    except Exception:
        return False

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Delete all non-cycling .fit files in place."
    )
    parser.add_argument("fit_dir", type=Path, help="Directory containing .fit files.")
    parser.add_argument(
        "-w", "--wet-run",
        action="store_true",
        help="Actually delete non-cycling files (without this flag, only a dry run is performed).",
    )
    args = parser.parse_args()

    if not args.fit_dir.is_dir():
        print(f"Error: '{args.fit_dir}' is not a valid directory.", file=sys.stderr)
        sys.exit(1)

    kept = deleted = 0
    for fit_path in sorted(args.fit_dir.rglob("*.fit")):
        if is_cycling_activity(fit_path):
            kept += 1
        else:
            if args.wet_run:
                fit_path.unlink()
            else:
                print(f"[DRY RUN] Would delete: {fit_path}")
            deleted += 1

    print(f"Kept {kept} cycling files, deleted {deleted} non-cycling files.")

if __name__ == "__main__":
    main()