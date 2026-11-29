
from pathlib import Path
import pydicom

root = Path(r"E:\lung_cancer_ai\dataset\LIDC-IDRI")

for patient_folder in sorted(root.iterdir()):

    if not patient_folder.is_dir():
        continue

    print("\n" + "=" * 60)
    print("PATIENT:", patient_folder.name)
    print("=" * 60)

    ct_uids = set()

    # Collect original CT SOP Instance UIDs
    for file_path in patient_folder.rglob("*.dcm"):
        ds = pydicom.dcmread(
            file_path,
            stop_before_pixels=True
        )

        if getattr(ds, "Modality", "") == "CT":
            ct_uids.add(str(ds.SOPInstanceUID))

    # Inspect SEG files
    seg_files = []

    for file_path in patient_folder.rglob("*.dcm"):

        ds = pydicom.dcmread(
            file_path,
            stop_before_pixels=True
        )

        if getattr(ds, "Modality", "") != "SEG":
            continue

        seg_files.append(file_path)

        references = set()

        for element in ds.iterall():
            if element.keyword == "ReferencedSOPInstanceUID":
                references.add(str(element.value))

        matched = references.intersection(ct_uids)

        segments = []

        for segment in getattr(ds, "SegmentSequence", []):
            segments.append(
                getattr(segment, "SegmentLabel", "Unknown")
            )

        print("\nSEG file:", file_path.name)
        print("Description:", getattr(ds, "SeriesDescription", "N/A"))
        print("Rows:", getattr(ds, "Rows", "N/A"))
        print("Columns:", getattr(ds, "Columns", "N/A"))
        print("Frames:", getattr(ds, "NumberOfFrames", "N/A"))
        print("Segmentation type:", getattr(ds, "SegmentationType", "N/A"))
        print("Segment labels:", segments)
        print("Referenced SOP UIDs:", len(references))
        print("References matching CT:", len(matched))

    print("\nTotal SEG files:", len(seg_files))
    print("Original CT instances:", len(ct_uids))

print("\nSEG metadata inspection completed!")
