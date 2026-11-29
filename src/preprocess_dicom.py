
import pydicom
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# Dataset location
dataset_path = Path(r"E:\lung_cancer_ai\dataset\LIDC-IDRI")

# Find the first DICOM image
dicom_files = list(dataset_path.rglob("*.dcm"))

if not dicom_files:
    raise FileNotFoundError("No DICOM files found")

# Read DICOM
ds = pydicom.dcmread(dicom_files[0])

# Extract pixel values
image = ds.pixel_array.astype(np.float32)

# Convert pixel values to Hounsfield Units
slope = float(ds.get("RescaleSlope", 1))
intercept = float(ds.get("RescaleIntercept", 0))

hu_image = image * slope + intercept

# Apply lung window
window_center = -600
window_width = 1500

lower = window_center - window_width / 2
upper = window_center + window_width / 2

lung_image = np.clip(hu_image, lower, upper)

# Normalize to 0–1
normalized_image = (
    (lung_image - lower) / (upper - lower)
)

# Display original and processed images
plt.figure(figsize=(10, 5))

plt.subplot(1, 2, 1)
plt.imshow(image, cmap="gray")
plt.title("Original CT Image")
plt.axis("off")

plt.subplot(1, 2, 2)
plt.imshow(normalized_image, cmap="gray", vmin=0, vmax=1)
plt.title("Processed Lung Image")
plt.axis("off")

plt.tight_layout()
plt.show()

print("Original image shape:", image.shape)
print("Processed image shape:", normalized_image.shape)
print("Preprocessing completed!")
