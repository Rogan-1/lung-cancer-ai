
from pathlib import Path
import csv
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

    file_path = patient_rows[0]["file_path"]

    ds = pydicom.dcmread(file_path)

    print("\nPatient:", patient)
    print("Pixel representation:", ds.PixelRepresentation)
    print("Bits stored:", ds.BitsStored)
    print("Pixel padding value:", ds.get("PixelPaddingValue", "Not specified"))
    print("Rescale slope:", ds.get("RescaleSlope", 1))
    print("Rescale intercept:", ds.get("RescaleIntercept", 0))
    print("Raw pixel minimum:", ds.pixel_array.min())
    print("Raw pixel maximum:", ds.pixel_array.max())

print("\nPadding inspection completed!")
