
from pathlib import Path
from collections import Counter, defaultdict
import pydicom

root = Path(r"E:\lung_cancer_ai\dataset\LIDC-IDRI")

for patient_folder in sorted(root.iterdir()):

    if not patient_folder.is_dir():
        continue

    print("\nPatient:", patient_folder.name)

    modality_counts = Counter()
    other_files = []

    for file_path in patient_folder.rglob("*.dcm"):

        try:
            ds = pydicom.dcmread(
                file_path,
                stop_before_pixels=True
            )

            modality = str(
                getattr(ds, "Modality", "UNKNOWN")
            )

            modality_counts[modality] += 1

            if modality != "CT":
                other_files.append((
                    file_path.name,
                    modality,
                    str(getattr(ds, "SeriesDescription", "N/A")),
                    str(getattr(ds, "SOPClassUID", "N/A"))
                ))

        except Exception as error:
            print("Could not read:", file_path.name, error)

    print("Modality counts:", dict(modality_counts))

    if other_files:
        print("\nNon-CT DICOM files:")

        for name, modality, description, sop_uid in other_files:
            print("File:", name)
            print("Modality:", modality)
            print("Description:", description)
            print("SOP Class UID:", sop_uid)
            print("-" * 40)

print("\nModality inspection completed!")
