
import pydicom
import matplotlib.pyplot as plt
from pathlib import Path

# Dataset location
dataset_path = Path(r"E:\lung_cancer_ai\dataset\LIDC-IDRI")

# Select the first DICOM file
dicom_files = list(dataset_path.rglob("*.dcm"))

if not dicom_files:
    print("No DICOM files found!")
else:
    dicom_file = dicom_files[0]

    # Read DICOM image
    dicom_data = pydicom.dcmread(dicom_file)

    # Extract image pixels
    image = dicom_data.pixel_array

    print("File:", dicom_file.name)
    print("Image shape:", image.shape)
    print("Modality:", dicom_data.get("Modality", "Unknown"))

    # Display CT image
    plt.imshow(image, cmap="gray")
    plt.title("Lung CT Scan")
    plt.axis("off")
    plt.show()
