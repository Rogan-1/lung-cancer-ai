
from pathlib import Path
import numpy as np
import pydicom
from scipy.ndimage import affine_transform

dataset_path = Path(r"E:\lung_cancer_ai\dataset")

volume_path = dataset_path / "processed_volumes"
mask_path = dataset_path / "padding_masks"

output_path = dataset_path / "resampled_volumes"
output_mask_path = dataset_path / "resampled_masks"

output_path.mkdir(exist_ok=True)
output_mask_path.mkdir(exist_ok=True)

patients = [
    "LIDC-IDRI-0006",
    "LIDC-IDRI-0008",
    "LIDC-IDRI-0009",
    "LIDC-IDRI-0011",
    "LIDC-IDRI-0012"
]

target_spacing = np.array([1.0, 1.0, 1.0])

for patient in patients:

    print("\nProcessing:", patient)

    volume = np.load(
        volume_path / f"{patient}_volume.npy"
    ).astype(np.float32)

    mask = np.load(
        mask_path / f"{patient}_mask.npy"
    ).astype(np.uint8)

    # Read DICOM spacing
    import csv

    manifest = dataset_path / "ct_series_manifest.csv"

    with open(manifest, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    patient_rows = [
        row for row in rows
        if row["patient"] == patient
    ]

    ds = pydicom.dcmread(
        patient_rows[0]["file_path"],
        stop_before_pixels=True
    )

    pixel_spacing = np.array(ds.PixelSpacing, dtype=float)

    slice_spacing = float(ds.SpacingBetweenSlices)

    # Array spacing order: Z, Y, X
    original_spacing = np.array([
        slice_spacing,
        pixel_spacing[0],
        pixel_spacing[1]
    ])

    # Calculate output dimensions while preserving
    # the physical distance between first and last voxels.
    output_shape = (
        np.round(
            (np.array(volume.shape) - 1)
            * original_spacing / target_spacing
        ).astype(int) + 1
    )

    # Mapping from output voxel coordinates
    # back to original input voxel coordinates.
    matrix = np.diag(
        target_spacing / original_spacing
    )

    # Padding-aware linear interpolation
    valid = mask.astype(np.float32)

    weighted_volume = volume * valid

    numerator = affine_transform(
        weighted_volume,
        matrix=matrix,
        output_shape=tuple(output_shape),
        order=1,
        mode="constant",
        cval=0.0
    )

    denominator = affine_transform(
        valid,
        matrix=matrix,
        output_shape=tuple(output_shape),
        order=1,
        mode="constant",
        cval=0.0
    )

    resampled_volume = np.full(
        tuple(output_shape),
        -1024.0,
        dtype=np.float32
    )

    valid_interpolation = denominator > 1e-6

    resampled_volume[valid_interpolation] = (
        numerator[valid_interpolation]
        / denominator[valid_interpolation]
    )

    # Nearest-neighbour interpolation for the mask
    resampled_mask = affine_transform(
        mask,
        matrix=matrix,
        output_shape=tuple(output_shape),
        order=0,
        mode="constant",
        cval=0
    ).astype(np.uint8)

    # Save output files
    np.save(
        output_path / f"{patient}_1mm.npy",
        resampled_volume
    )

    np.save(
        output_mask_path / f"{patient}_mask_1mm.npy",
        resampled_mask
    )

    print("Original shape:", volume.shape)
    print("Original spacing:", original_spacing)
    print("New shape:", resampled_volume.shape)
    print("Target spacing:", target_spacing)
    print("Valid mask voxels:", np.count_nonzero(resampled_mask))
    print("Resampled CT minimum:", resampled_volume.min())
    print("Resampled CT maximum:", resampled_volume.max())
    print("Status: SUCCESS")

print("\nAll CT volumes resampled successfully!")
