
from pathlib import Path

dataset_path = Path(r"E:\lung_cancer_ai\dataset\LIDC-IDRI")

case_folders = [p for p in dataset_path.iterdir() if p.is_dir()]

print("Number of case folders:", len(case_folders))

for case in case_folders:
    dicom_files = list(case.rglob("*.dcm"))

    print("\nCase:", case.name)
    print("DICOM files:", len(dicom_files))

    if len(dicom_files) > 0:
        print("Status: DICOM files found")
    else:
        print("Status: No .dcm files found")
