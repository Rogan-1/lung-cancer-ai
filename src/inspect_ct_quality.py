
from pathlib import Path
import numpy as np
import pydicom
import matplotlib.pyplot as plt

dataset_path = Path(r"E:\lung_cancer_ai\dataset")
volume_path = dataset_path / "processed_volumes"

patients = [
    "LIDC-IDRI-0006",
    "LIDC-IDRI-0008",
    "LIDC-IDRI-0009",
    "LIDC-IDRI-0011",
    "LIDC-IDRI-0012"
]

fig, axes = plt.subplots(1, 5, figsize=(18, 5))

for ax, patient in zip(axes, patients):

    file_path = volume_path / f"{patient}_volume.npy"
    volume = np.load(file_path, mmap_mode="r")

    middle_index = volume.shape[0] // 2
    image = np.asarray(volume[middle_index])

    # Display using a lung window
    display_image = np.clip(image, -1350, 150)

    print("\nPatient:", patient)
    print("Shape:", volume.shape)
    print("Minimum HU:", int(image.min()))
    print("Maximum HU:", int(image.max()))
    print("Percentiles:", np.percentile(
        image, [1, 5, 50, 95, 99]
    ))

    # Check DICOM padding metadata
    manifest = dataset_path / "ct_series_manifest.csv"

    import csv

    with open(manifest, "r", encoding="utf-8") as f:
        rows = [
            row for row in csv.DictReader(f)
            if row["patient"] == patient
        ]

    ds = pydicom.dcmread(
        rows[middle_index]["file_path"],
        stop_before_pixels=True
    )

    print("Pixel padding value:",
          ds.get("PixelPaddingValue", "Not specified"))

    print("Padding range limit:",
          ds.get("PixelPaddingRangeLimit", "Not specified"))

    ax.imshow(display_image, cmap="gray", vmin=-1350, vmax=150)
    ax.set_title(patient)
    ax.axis("off")

plt.tight_layout()
plt.show()

print("\nCT quality inspection completed!")
