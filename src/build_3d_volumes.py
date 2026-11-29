
from pathlib import Path
import csv
import numpy as np
import pydicom
from collections import defaultdict

# Project folders
dataset_path = Path(r"E:\lung_cancer_ai\dataset")

manifest_path = dataset_path / "ct_series_manifest.csv"

output_path = dataset_path / "processed_volumes"
output_path.mkdir(parents=True, exist_ok=True)

# Group CT slices by patient
patient_slices = defaultdict(list)

with open(manifest_path, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        patient_slices[row["patient"]].append(row)

# Process one patient at a time
for patient, slices in sorted(patient_slices.items()):

    print("\nProcessing patient:", patient)

    slices.sort(key=lambda x: int(x["slice_index"]))

    volume_slices = []

    for item in slices:

        dicom_path = Path(item["file_path"])
        ds = pydicom.dcmread(dicom_path)

        # Read CT pixel values
        image = ds.pixel_array.astype(np.float32)

        # Convert pixel values to Hounsfield Units
        slope = float(ds.get("RescaleSlope", 1))
        intercept = float(ds.get("RescaleIntercept", 0))

        hu_image = image * slope + intercept

        volume_slices.append(hu_image)

    # Check that all slices have the same dimensions
    shapes = {image.shape for image in volume_slices}

    if len(shapes) != 1:
        print("Skipped: inconsistent slice dimensions")
        continue

    # Combine slices into a 3D volume
    volume = np.stack(volume_slices, axis=0)

    # Store HU values as 16-bit integers
    volume = np.rint(volume).astype(np.int16)

    # Save the volume
    save_file = output_path / f"{patient}_volume.npy"
    np.save(save_file, volume)

    print("Volume shape:", volume.shape)
    print("Minimum HU:", volume.min())
    print("Maximum HU:", volume.max())
    print("Saved:", save_file)

print("\n3D CT volume preparation completed!")
