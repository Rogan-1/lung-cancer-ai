
from pathlib import Path
import csv
import numpy as np
import pydicom

dataset_path = Path(r"E:\lung_cancer_ai\dataset")
manifest = dataset_path / "ct_series_manifest.csv"

patients = [
    "LIDC-IDRI-0006",
    "LIDC-IDRI-0008",
    "LIDC-IDRI-0009",
    "LIDC-IDRI-0011",
    "LIDC-IDRI-0012"
]

with open(manifest, "r", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

for patient in patients:

    patient_rows = [
        row for row in rows
        if row["patient"] == patient
    ]

    datasets = [
        pydicom.dcmread(row["file_path"], stop_before_pixels=True)
        for row in patient_rows
    ]

    first = datasets[0]

    orientation = np.array(
        first.ImageOrientationPatient, dtype=float
    )

    row_direction = orientation[:3]
    column_direction = orientation[3:]

    normal = np.cross(row_direction, column_direction)

    positions = np.array([
        np.dot(
            np.array(ds.ImagePositionPatient, dtype=float),
            normal
        )
        for ds in datasets
    ])

    spacing_differences = np.abs(np.diff(positions))

    pixel_spacings = np.array([
        ds.PixelSpacing for ds in datasets
    ], dtype=float)

    orientations = np.array([
        ds.ImageOrientationPatient for ds in datasets
    ], dtype=float)

    print("\nPatient:", patient)
    print("Number of CT slices:", len(datasets))
    print("Pixel spacing:", first.PixelSpacing)
    print("Median slice spacing:",
          np.median(spacing_differences))
    print("Minimum slice spacing:",
          np.min(spacing_differences))
    print("Maximum slice spacing:",
          np.max(spacing_differences))
    print("Pixel spacing consistent:",
          np.allclose(pixel_spacings, pixel_spacings[0]))
    print("Orientation consistent:",
          np.allclose(orientations, orientations[0]))

print("\nSpacing consistency inspection completed!")
