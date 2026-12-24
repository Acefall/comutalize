# Data Acquisition
1. download your user data from garmin at `https://www.garmin.com/account/datamanagement`
2. Extract the zip and rename the directory to `garminExport`
3. delete all folders except DI_CONNECT
4. Inside DI_CONNECT keep only `DI-Connect-Uploaded-Files/` and `DI-Connect-Fitness/`
5. Extract all zip files in `DI_CONNECT/DI-Connect-Uploaded-Files` in place.
6. Verify: There should be `.fit` files in `garminExport\DI_CONNECT\DI-Connect-Uploaded-Files\UploadedFiles_0-_Part1`
7. Throw out every non cycling activity with `python .\data_acquisition\keep_only_cycling_fit_files.py .\garminExport\ --wet-run`
8. Keep only `*summarizedActivities.json` files in `DI-Connect-Uploaded-Files/`. 