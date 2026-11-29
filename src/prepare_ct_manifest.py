
from pathlib import Path
import pydicom
import csv

dataset_path = Path(r"E:\lung_cancer_ai\dataset\LIDC-IDRI")

output_path = Path(
    r"E:\lung_cancer_ai\dataset\ct_series_manifest.csv"
)

all_rows = []

case_folders = [
    folder for folder in dataset_path.iterdir()
    if folder.is_dir()
]

for case in sorted(case_folders):

    print("\nProcessing:", case.name)

    ct_series = {}

    # Find CT images and group them by series
    for file in case.rglob("*.dcm"):
        try:
            ds = pydicom.dcmread(
                file,
                stop_before_pixels=True
            )

            if ds.get("Modality") != "CT":
                continue

            uid = str(ds.SeriesInstanceUID)

            ct_series.setdefault(uid, []).append(
                (file, ds)
            )

        except Exception as error:
            print("Skipped:", file.name, error)

    if not ct_series:
        print("No CT series found!")
        continue

    # Select the CT series with the most slices
    selected_uid = max(
        ct_series,
        key=lambda uid: len(ct_series[uid])
    )

    slices = ct_series[selected_uid]

    # Sort slices by their physical position
    def slice_position(item):
        file, ds = item

        position = ds.get("ImagePositionPatient")

        if position is not None:
            return float(position[2])

        return float(ds.get("InstanceNumber", 0))

    slices.sort(key=slice_position)

    print("Selected CT slices:", len(slices))

    # Add each slice to the manifest
    for index, (file, ds) in enumerate(slices):

        position = ds.get("ImagePositionPatient")

        z_position = (
            float(position[2])
            if position is not None
            else ""
        )

        all_rows.append({
            "patient": case.name,
            "series_uid": selected_uid,
            "slice_index": index,
            "file_path": str(file),
            "z_position": z_position
        })

# Save the manifest
with open(
    output_path,
    "w",
    newline="",
    encoding="utf-8"
) as csvfile:

    fieldnames = [
        "patient",
        "series_uid",
        "slice_index",
        "file_path",
        "z_position"
    ]

    writer = csv.DictWriter(
        csvfile,
        fieldnames=fieldnames
    )

    writer.writeheader()
    writer.writerows(all_rows)

print("\nCT manifest created successfully!")
print("Total CT slices:", len(all_rows))
print("Saved at:", output_path)
