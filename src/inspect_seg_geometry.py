
from pathlib import Path
import pydicom

root = Path(r"E:\lung_cancer_ai\dataset\LIDC-IDRI")

for patient_folder in sorted(root.iterdir()):

    if not patient_folder.is_dir():
        continue

    print("\n" + "=" * 65)
    print("PATIENT:", patient_folder.name)
    print("=" * 65)

    for file_path in patient_folder.rglob("*.dcm"):

        ds = pydicom.dcmread(file_path, stop_before_pixels=True)

        if getattr(ds, "Modality", "") != "SEG":
            continue

        print("\nSEG:", file_path.name)
        print("Description:", ds.SeriesDescription)

        frames = getattr(
            ds, "PerFrameFunctionalGroupsSequence", []
        )

        print("Number of frame groups:", len(frames))

        for index, frame in enumerate(frames):

            print("\nFrame:", index)

            if hasattr(frame, "PlanePositionSequence"):
                position = frame.PlanePositionSequence[0]
                print(
                    "Image position:",
                    getattr(position, "ImagePositionPatient", "N/A")
                )

            if hasattr(frame, "PlaneOrientationSequence"):
                orientation = frame.PlaneOrientationSequence[0]
                print(
                    "Image orientation:",
                    getattr(orientation, "ImageOrientationPatient", "N/A")
                )

            if hasattr(frame, "DerivationImageSequence"):
                derivation = frame.DerivationImageSequence[0]

                if hasattr(derivation, "SourceImageSequence"):
                    for source in derivation.SourceImageSequence:
                        print(
                            "Referenced CT SOP UID:",
                            getattr(source, "ReferencedSOPInstanceUID", "N/A")
                        )

print("\nSEG geometry inspection completed!")
