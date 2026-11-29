
from pathlib import Path
import csv
import numpy as np
import pydicom

dataset_path = Path(r"E:\lung_cancer_ai\dataset")
manifest = dataset_path / "ct_series_manifest.csv"

with open(manifest, "r", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

patients = [
    "LIDC-IDRI-0006",
    "LIDC-IDRI-0008",
    "LIDC-IDRI-0009",
    "LIDC-IDRI-0011",
    "LIDC-IDRI-0012"
]

for patient in patients:

    patient_rows = [
        row for row in rows
        if row["patient"] == patient
    ]

    total_padding_pixels = 0
    slices_with_padding = 0
    padding_values = set()

    print("\nPatient:", patient)

    for row in patient_rows:

        ds = pydicom.dcmread(row["file_path"])
        pixels = ds.pixel_array

        padding = ds.get("PixelPaddingValue", None)

        if padding is None:
            continue

        padding = int(padding)

        # Convert unsigned representation to signed
        if (
            ds.PixelRepresentation == 1
            and padding >= 2 ** (ds.BitsStored - 1)
        ):
            padding -= 2 ** ds.BitsStored

        padding_values.add(padding)

        count = np.count_nonzero(pixels == padding)

        if count > 0:
            slices_with_padding += 1
            total_padding_pixels += count

    print("CT slices:", len(patient_rows))
    print("Padding values:", padding_values)
    print("Slices containing padding:", slices_with_padding)
    print("Total padding pixels:", total_padding_pixels)

print("\nComplete padding analysis finished!")
p