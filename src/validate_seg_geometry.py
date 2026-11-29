
from pathlib import Path
import pydicom
import numpy as np

root = Path(r"E:\lung_cancer_ai\dataset\LIDC-IDRI")

print("SEG GEOMETRY VALIDATION")
print("=" * 65)

for patient_folder in sorted(root.iterdir()):

    if not patient_folder.is_dir():
        continue

    print("\nPATIENT:", patient_folder.name)

    for path in patient_folder.rglob("*.dcm"):

        ds = pydicom.dcmread(path)

        if getattr(ds, "Modality", "") != "SEG":
            continue

        print("\nSEG:", path.name)
        print("Description:", getattr(ds, "SeriesDescription", "N/A"))
        print("Rows:", ds.Rows)
        print("Columns:", ds.Columns)
        print("Number of frames:", getattr(ds, "NumberOfFrames", 1))

        if hasattr(ds, "SharedFunctionalGroupsSequence"):
            shared = ds.SharedFunctionalGroupsSequence[0]

            if hasattr(shared, "PixelMeasuresSequence"):
                measures = shared.PixelMeasuresSequence[0]
                print("Pixel spacing:", measures.PixelSpacing)

        if hasattr(ds, "PerFrameFunctionalGroupsSequence"):

            for i, frame in enumerate(ds.PerFrameFunctionalGroupsSequence):

                print(" Frame:", i)

                if hasattr(frame, "PlanePositionSequence"):
                    position = frame.PlanePositionSequence[0]
                    print("  Position:", position.ImagePositionPatient)

                if hasattr(frame, "DerivationImageSequence"):
                    derivation = frame.DerivationImageSequence[0]

                    if hasattr(derivation, "SourceImageSequence"):
                        source = derivation.SourceImageSequence[0]
                        print(
                            "  Referenced CT UID:",
                            source.ReferencedSOPInstanceUID
                        )

print("\nSEG geometry inspection completed!")
