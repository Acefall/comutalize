from pathlib import Path
from fitparse import FitFile
from datetime import datetime, duration, timezone
import json


# for each .fit file find the respective entry in the *summarizedActivities.json file
# Store the attributes from the summarizedActivities.json file with the path to the fit file in a csv.


def load_all_summarized_activities(directory: Path) -> dict:
    json_file_paths = sorted(Path(".").glob("*_summarizedActivities.json"))
    activities = []
    for json_file_path in json_file_paths:
        with open(json_file_path, "r", encoding="utf-8") as json_file:
            data = json.load(json_file)
        activities.extend(data[0]["summarizedActivitiesExport"])
        

def build_start_time_index(activities: dict) -> dict:
    index = {}
    for activity in activities:
        index[activity["startTimeGmt"] / 1000] = activity

    return index

def get_start_time(fit_path: Path):
    fit = FitFile(str(fit_path))
    session = next(fit.get_messages("session"), None)
    if not session:
        return None

    s = session.get_values()
    start_dt = s.get("start_time")
    if not start_dt:
        return None

    start_time = int(start_dt.replace(tzinfo=timezone.utc).timestamp())
    return start_time

def get_summarized_activity(timestamp: datetime, index: dict) -> dict:
    offsets = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5]
    for offset in offsets:
        activity = index.get(timestamp - offset)
        if activity is not None:
            return activity

    return None

def main():
    # rglob all fit files in given directory.

    summarized_activities = load_all_summarized_activities(directory)
    indexed_activities = build_start_time_index(summarized_activities)

    # For each fit file
    start_time = get_start_time(fit_path)
    summarized_activity = get_summarized_activity(start_time)

    # selected columns = [] TODO

    # add to pandas df

    # store pandas df


