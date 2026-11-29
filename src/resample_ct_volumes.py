
from pathlib import Path
import csv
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

manifest = dataset_path / "ct_series_manifest.csv"

with open(manifest, "r", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

for patient in patients:

    print("\nProcessing:", patient)

    patient_rows = [
        row for row in rows
        if row["patient"] == patient
    ]

    volume = np.load(
        volume_path / f"{patient}_volume.npy"
    ).astype(np.float32)

    mask = np.load(
        mask_path / f"{patient}_mask.npy"
    ).astype(np.uint8)

    if volume.shape != mask.shape:
        raise ValueError("Volume and mask shapes do not match")

    # Read metadata from all CT slices
    datasets = [
        pydicom.dcmread(
            row["file_path"],
            stop_before_pixels=True
        )
        for row in patient_rows
    ]

    first = datasets[0]

    pixel_spacing = np.array(
        first.PixelSpacing,
        dtype=float
    )

    # Calculate slice positions using the image orientation
    orientation = np.array(
        first.ImageOrientationPatient,
        dtype=float
    )

    normal = np.cross(
        orientation[:3],
        orientation[3:]
    )

    positions = np.array([
        np.dot(
            np.array(ds.ImagePositionPatient, dtype=float),
            normal
        )
        for ds in datasets
    ])

    slice_distances = np.abs(np.diff(positions))
    slice_spacing = float(np.median(slice_distances))

    # Array spacing order: Z, Y, X
    original_spacing = np.array([
        slice_spacing,
        pixel_spacing[0],
        pixel_spacing[1]
    ])

    # Calculate new dimensions
    output_shape = (
        np.round(
            (np.array(volume.shape) - 1)
            * original_spacing / target_spacing
        ).astype(int) + 1
    )

    # Output coordinates mapped to input coordinates
    matrix = np.diag(
        target_spacing / original_spacing
    )

    # Padding-aware CT interpolation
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

    # Nearest-neighbour interpolation for masks
    resampled_mask = affine_transform(
        mask,
        matrix=matrix,
        output_shape=tuple(output_shape),
        order=0,
        mode="constant",
        cval=0
    ).astype(np.uint8)

    # Save without modifying original data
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
    print("Status: SUCCESS")

print("\nAll CT volumes resampled successfully!")
