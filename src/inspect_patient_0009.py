
from pathlib import Path
import csv
import numpy as np
import pydicom
import matplotlib.pyplot as plt

dataset_path = Path(r"E:\lung_cancer_ai\dataset")
manifest = dataset_path / "ct_series_manifest.csv"

with open(manifest, "r", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

patient_rows = [
    row for row in rows
    if row["patient"] == "LIDC-IDRI-0009"
]

indices = [0, 64, 128, 192, 255]

fig, axes = plt.subplots(1, 5, figsize=(18, 5))

for ax, index in zip(axes, indices):

    ds = pydicom.dcmread(
        patient_rows[index]["file_path"]
    )

    raw = ds.pixel_array.astype(np.float32)

    hu = (
        raw * float(ds.get("RescaleSlope", 1))
        + float(ds.get("RescaleIntercept", 0))
    )

    padding = int(ds.PixelPaddingValue)

    if (
        ds.PixelRepresentation == 1
        and padding >= 2 ** (ds.BitsStored - 1)
    ):
        padding -= 2 ** ds.BitsStored

    print("\nSlice:", index)
    print("Padding value:", padding)
    print("Padding pixel count:", np.count_nonzero(raw == padding))
    print("Raw minimum:", raw.min())
    print("Raw maximum:", raw.max())
    print("HU minimum:", hu.min())
    print("HU maximum:", hu.max())

    ax.imshow(
        np.clip(hu, -1350, 150),
        cmap="gray",
        vmin=-1350,
        vmax=150
    )

    ax.set_title(f"Slice {index}")
    ax.axis("off")

plt.tight_layout()
plt.show()
