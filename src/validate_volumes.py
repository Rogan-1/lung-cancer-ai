
from pathlib import Path
import numpy as np
import csv
from collections import defaultdict
import pydicom

dataset_path = Path(r"E:\lung_cancer_ai\dataset")

volume_path = dataset_path / "processed_volumes"
manifest_path = dataset_path / "ct_series_manifest.csv"

patient_slices = defaultdict(list)

with open(manifest_path, "r", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        patient_slices[row["patient"]].append(row)

print("3D CT VOLUME VALIDATION")

for patient in sorted(patient_slices):

    file_path = volume_path / f"{patient}_volume.npy"

    if not file_path.exists():
        print("\nMissing volume:", patient)
        continue

    # Load without copying the entire volume into memory
    volume = np.load(file_path, mmap_mode="r")

    print("\nPatient:", patient)
    print("Volume shape:", volume.shape)
    print("Data type:", volume.dtype)
    print("Minimum HU:", volume.min())
    print("Maximum HU:", volume.max())

    rows = sorted(
        patient_slices[patient],
        key=lambda x: int(x["slice_index"])
    )

    # Check CT slice positions
    positions = [
        float(row["z_position"])
        for row in rows
        if row["z_position"] != ""
    ]

    if len(positions) > 1:
        differences = np.abs(np.diff(positions))

        print("Median slice spacing:",
              round(float(np.median(differences)), 3), "mm")

        print("Maximum spacing difference:",
              round(float(np.max(differences)), 3), "mm")

    # Check pixel spacing and orientation
    middle_file = rows[len(rows) // 2]["file_path"]
    ds = pydicom.dcmread(middle_file, stop_before_pixels=True)

    print("Pixel spacing:", ds.get("PixelSpacing"))
    print("Image orientation:", ds.get("ImageOrientationPatient"))

print("\nVolume validation completed!")
