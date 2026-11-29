
from pathlib import Path
import pydicom

dataset_path = Path(r"E:\lung_cancer_ai\dataset\LIDC-IDRI")

case_folders = [p for p in dataset_path.iterdir() if p.is_dir()]

print("CT DATASET SERIES INSPECTION")

for case in case_folders:
    files = list(case.rglob("*.dcm"))
    series = {}

    for file in files:
        try:
            ds = pydicom.dcmread(
                file,
                stop_before_pixels=True
            )

            uid = str(ds.get("SeriesInstanceUID", "Unknown"))

            if uid not in series:
                series[uid] = {
                    "count": 0,
                    "description": ds.get("SeriesDescription", "Unknown"),
                    "modality": ds.get("Modality", "Unknown")
                }

            series[uid]["count"] += 1

        except Exception as error:
            print("Could not read:", file.name)

    print("\nPatient folder:", case.name)
    print("Total DICOM files:", len(files))
    print("Number of series:", len(series))

    for number, (uid, details) in enumerate(series.items(), start=1):
        print("\nSeries:", number)
        print("Images:", details["count"])
        print("Modality:", details["modality"])
        print("Description:", details["description"])
