from ultralytics import YOLO
import os
import numpy as np
import pandas as pd

# =====================================
# SETTINGS
# =====================================

MODEL_PATH = r"C:\Users\ladso\OneDrive\Desktop\CATERPILLAR_FINALE\ML_Model\runs\segment\train\weights\best.pt"

IMAGE_FOLDER = r"C:\Users\ladso\OneDrive\Desktop\CATERPILLAR_FINALE\ML_Model\threshold_test"

OUTPUT_EXCEL = r"C:\Users\ladso\OneDrive\Desktop\CATERPILLAR_FINALE\ML_Model\threshold_results.xlsx"

CONFIDENCE_THRESHOLD = 0.25

COVERAGE_THRESHOLD = 2.0

BLOB_THRESHOLD = 5000

# =====================================
# LOAD MODEL
# =====================================

print("Loading YOLO Model...")

model = YOLO(MODEL_PATH)

results_list = []

# =====================================
# PROCESS IMAGES
# =====================================

for image_name in sorted(os.listdir(IMAGE_FOLDER)):

    if not image_name.lower().endswith(
        (".jpg", ".jpeg", ".png", ".bmp")
    ):
        continue

    image_path = os.path.join(
        IMAGE_FOLDER,
        image_name
    )

    print(
        f"Processing: {image_name}"
    )

    result = model.predict(
        source=image_path,
        conf=CONFIDENCE_THRESHOLD,
        verbose=False
    )[0]

    blobs = 0
    residue_pixels = 0
    largest_blob = 0
    coverage = 0
    avg_conf = 0
    max_conf = 0

    if result.masks is not None:

        masks = result.masks.data.cpu().numpy()

        blobs = len(masks)

        combined_mask = np.zeros_like(
            masks[0],
            dtype=np.uint8
        )

        for mask in masks:

            binary = (
                mask > 0.5
            ).astype(np.uint8)

            combined_mask = np.maximum(
                combined_mask,
                binary
            )

            pixels = int(
                np.sum(binary)
            )

            largest_blob = max(
                largest_blob,
                pixels
            )

        residue_pixels = int(
            np.sum(combined_mask)
        )

        h = combined_mask.shape[0]
        w = combined_mask.shape[1]

        coverage = (
            residue_pixels /
            (h * w)
        ) * 100

        confs = (
            result.boxes.conf
            .cpu()
            .numpy()
        )

        avg_conf = float(
            np.mean(confs)
        )

        max_conf = float(
            np.max(confs)
        )

    # ==========================
    # DECISION
    # ==========================

    if (
        coverage > COVERAGE_THRESHOLD
        or
        largest_blob > BLOB_THRESHOLD
    ):
        decision = "SCRAPE"
    else:
        decision = "NO SCRAPE"

    results_list.append({

        "Image":
        image_name,

        "Blobs":
        blobs,

        "ResiduePixels":
        residue_pixels,

        "LargestBlobPixels":
        largest_blob,

        "CoveragePercent":
        round(
            coverage,
            3
        ),

        "AverageConfidence":
        round(
            avg_conf,
            3
        ),

        "MaxConfidence":
        round(
            max_conf,
            3
        ),

        "Decision":
        decision
    })

# =====================================
# SAVE EXCEL
# =====================================

df = pd.DataFrame(
    results_list
)

df.to_excel(
    OUTPUT_EXCEL,
    index=False
)

print("\nDone.")

print(
    f"Saved to:\n{OUTPUT_EXCEL}"
)