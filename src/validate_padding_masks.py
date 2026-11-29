
from pathlib import Path
import numpy as np

dataset_path = Path(r"E:\lung_cancer_ai\dataset")

volume_path = dataset_path / "processed_volumes"
mask_path = dataset_path / "padding_masks"

patients = [
    "LIDC-IDRI-0006",
    "LIDC-IDRI-0008",
    "LIDC-IDRI-0009",
    "LIDC-IDRI-0011",
    "LIDC-IDRI-0012"
]

print("PADDING MASK VALIDATION")

for patient in patients:

    volume = np.load(
        volume_path / f"{patient}_volume.npy",
        mmap_mode="r"
    )

    mask = np.load(
        mask_path / f"{patient}_mask.npy",
        mmap_mode="r"
    )

    print("\nPatient:", patient)
    print("Volume shape:", volume.shape)
    print("Mask shape:", mask.shape)
    print("Mask values:", np.unique(mask))

    if volume.shape == mask.shape and set(np.unique(mask)).issubset({0, 1}):
        print("Status: PASSED")
    else:
        print("Status: FAILED")

print("\nMask validation completed!")
