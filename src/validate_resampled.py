
from pathlib import Path
import numpy as np

base = Path(r"E:\lung_cancer_ai\dataset")

volume_dir = base / "resampled_volumes"
mask_dir = base / "resampled_masks"

patients = [
    "LIDC-IDRI-0006",
    "LIDC-IDRI-0008",
    "LIDC-IDRI-0009",
    "LIDC-IDRI-0011",
    "LIDC-IDRI-0012"
]

all_passed = True

for patient in patients:

    print("\nPatient:", patient)

    volume_file = volume_dir / f"{patient}_1mm.npy"
    mask_file = mask_dir / f"{patient}_mask_1mm.npy"

    if not volume_file.exists() or not mask_file.exists():
        print("FAILED: Output file missing")
        all_passed = False
        continue

    volume = np.load(volume_file)
    mask = np.load(mask_file)

    print("Volume shape:", volume.shape)
    print("Mask shape:", mask.shape)
    print("Volume dtype:", volume.dtype)
    print("Mask values:", np.unique(mask))
    print("HU minimum:", np.min(volume))
    print("HU maximum:", np.max(volume))
    print("Finite values:", np.isfinite(volume).all())

    checks = [
        volume.shape == mask.shape,
        np.isfinite(volume).all(),
        set(np.unique(mask)).issubset({0, 1}),
        np.min(volume) >= -4000,
        np.max(volume) <= 4000
    ]

    if all(checks):
        print("STATUS: PASSED")
    else:
        print("STATUS: FAILED")
        all_passed = False

print("\n----------------------------")

if all_passed:
    print("ALL RESAMPLED VOLUMES PASSED!")
else:
    print("VALIDATION NEEDS ATTENTION!")
