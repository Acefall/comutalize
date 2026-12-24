from pathlib import Path
import sys
from fitparse import FitFile
from datetime import timezone
import json
import argparse

import pandas as pd


# Add or remove JSON keys here.
SELECTED_COLUMNS = [
    "bmrCalories",
]


def load_all_summarized_activities(directory: Path) -> list:
    activities = []
    for json_file_path in sorted(directory.rglob("*summarizedActivities.json")):
        with open(json_file_path, "r", encoding="utf-8") as json_file:
            print(f"Loading {json_file_path}...")
            data = json.load(json_file)
        activities.extend(data[0]["summarizedActivitiesExport"])
    return activities


def build_start_time_index(activities: list) -> dict:
    return {
        int(activity["startTimeGmt"] / 1000): activity
        for activity in activities
    }


def get_start_time(fit_path: Path) -> int:
    fit = FitFile(str(fit_path))
    session = next(fit.get_messages("session"), None)
    if not session:
        return None

    start_dt = session.get_values().get("start_time")
    if not start_dt:
        return None

    return int(start_dt.replace(tzinfo=timezone.utc).timestamp())


def get_summarized_activity(timestamp: int, index: dict) -> dict:
    if timestamp is None:
        return None

    for offset in [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5]:
        activity = index.get(timestamp - offset)
        if activity is not None:
            return activity
    return None


def main():
    parser = argparse.ArgumentParser(description="Convert Garmin FIT activities to CSV.")
    parser.add_argument("fit_dir", type=Path, help="Directory containing .fit files.")
    parser.add_argument("activities_dir", type=Path, help="Directory containing *summarizedActivities.json files.")
    parser.add_argument("--output", type=Path, default=Path("garmin_activities.csv"))
    args = parser.parse_args()

    if not args.fit_dir.is_dir():
        print(f"Error: '{args.fit_dir}' is not a valid directory.", file=sys.stderr)
        sys.exit(1)

    if not args.activities_dir.is_dir():
        print(f"Error: '{args.activities_dir}' is not a valid directory.", file=sys.stderr)
        sys.exit(1)

    summarized_activities = load_all_summarized_activities(args.activities_dir)
    indexed_activities = build_start_time_index(summarized_activities)

    rows = []
    for fit_path in args.fit_dir.rglob("*.fit"):
        print(f"Processing {fit_path}...")
        start_time = get_start_time(fit_path)
        summarized_activity = get_summarized_activity(start_time, indexed_activities)

        if summarized_activity is None:
            print(f"No summarized activity found for {fit_path}")
            continue

        row = {
            "fit_file_path": str(fit_path),
            "start_time": start_time,
        }
        row.update({
            column: summarized_activity.get(column)
            for column in SELECTED_COLUMNS
        })
        rows.append(row)

    df = pd.DataFrame(rows)
    df.to_csv(args.output, index=False)
    print(f"Saved {len(df)} activities to {args.output}")


if __name__ == "__main__":
    main()



