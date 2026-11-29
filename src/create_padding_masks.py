
from pathlib import Path
import csv
import numpy as np
import pydicom

dataset_path = Path(r"E:\lung_cancer_ai\dataset")
manifest = dataset_path / "ct_series_manifest.csv"

output_path = dataset_path / "padding_masks"
output_path.mkdir(exist_ok=True)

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

    masks = []
    total_padding = 0

    print("\nProcessing:", patient)

    for row in patient_rows:

        ds = pydicom.dcmread(row["file_path"])
        pixels = ds.pixel_array

        padding = ds.get("PixelPaddingValue", None)

        if padding is None:
            valid_mask = np.ones(pixels.shape, dtype=np.uint8)
        else:
            padding = int(padding)

            if (
                ds.PixelRepresentation == 1
                and padding >= 2 ** (ds.BitsStored - 1)
            ):
                padding -= 2 ** ds.BitsStored

            valid_mask = (pixels != padding).astype(np.uint8)

        total_padding += np.count_nonzero(valid_mask == 0)
        masks.append(valid_mask)

    mask_volume = np.stack(masks, axis=0)

    save_file = output_path / f"{patient}_mask.npy"
    np.save(save_file, mask_volume)

    print("Mask shape:", mask_volume.shape)
    print("Valid pixels:", np.count_nonzero(mask_volume == 1))
    print("Padding pixels:", total_padding)
    print("Saved:", save_file)

print("\nAll padding masks created successfully!")
