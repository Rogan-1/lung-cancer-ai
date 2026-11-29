
from pathlib import Path
import pydicom
import numpy as np

root = Path(r"E:\lung_cancer_ai\dataset\LIDC-IDRI")

print("SEGMENTATION PIXEL INSPECTION")
print("=" * 60)

total_seg_files = 0
total_positive_pixels = 0

for patient_folder in sorted(root.iterdir()):

    if not patient_folder.is_dir():
        continue

    print("\nPATIENT:", patient_folder.name)

    for file_path in patient_folder.rglob("*.dcm"):

        ds = pydicom.dcmread(file_path)

        if getattr(ds, "Modality", "") != "SEG":
            continue

        total_seg_files += 1

        pixel_array = ds.pixel_array

        positive_pixels = int(np.count_nonzero(pixel_array))
        total_pixels = int(pixel_array.size)

        total_positive_pixels += positive_pixels

        print("\nSEG:", file_path.name)
        print("Description:", getattr(ds, "SeriesDescription", "N/A"))
        print("Pixel array shape:", pixel_array.shape)
        print("Data type:", pixel_array.dtype)
        print("Unique values:", np.unique(pixel_array))
        print("Positive pixels:", positive_pixels)
        print("Total pixels:", total_pixels)

print("\n" + "=" * 60)
print("TOTAL SEG FILES:", total_seg_files)
print("TOTAL POSITIVE PIXELS:", total_positive_pixels)
print("SEG pixel inspection completed!")
