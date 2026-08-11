from ultralytics import YOLO
import cv2
import serial
import numpy as np
import time

# =====================================
# SETTINGS
# =====================================

MODEL_PATH = r"C:\Users\ladso\OneDrive\Desktop\CATERPILLAR_FINALE\ML_Model\runs\segment\train\weights\best.pt"

COM_PORT = "COM12"
BAUD = 9600

INITIAL_LOAD_THRESHOLD = 2.0
COVERAGE_THRESHOLD = 2.0
BLOB_THRESHOLD = 5000
CONFIDENCE_THRESHOLD = 0.25

# =====================================
# LOAD MODEL
# =====================================

print("Loading YOLO...")

model = YOLO(MODEL_PATH)

# =====================================
# CAMERA
# =====================================

print("Searching For Camera...")

cap = None

for index in range(5):

    test_cap = cv2.VideoCapture(index)

    if test_cap.isOpened():

        ret, frame = test_cap.read()

        if ret:

            print(
                f"Camera Found At Index {index}"
            )

            cap = test_cap
            break

    test_cap.release()

if cap is None:

    print("No Camera Found")
    exit()

for _ in range(20):
    cap.read()

# =====================================
# SERIAL
# =====================================

print("Opening Serial...")

arduino = serial.Serial(
    COM_PORT,
    BAUD,
    timeout=1
)

time.sleep(2)

arduino.reset_input_buffer()

print("System Ready")

# =====================================
# DETECTION FUNCTION
# =====================================

def analyze_frame():

    for _ in range(5):
        cap.read()

    ret, frame = cap.read()

    if not ret:
        return 0, 0

    result = model.predict(
        source=frame,
        conf=CONFIDENCE_THRESHOLD,
        verbose=False
    )[0]

    if result.masks is None:

        print(
            "No Masks Detected"
        )

        return 0, 0

    masks = result.masks.data.cpu().numpy()

    combined_mask = np.zeros_like(
        masks[0],
        dtype=np.uint8
    )

    largest_blob = 0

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

    h, w = frame.shape[:2]

    coverage = (
        residue_pixels /
        (h * w)
    ) * 100

    print("\n--------------------")
    print(
        f"Coverage = {coverage:.3f}%"
    )
    print(
        f"Largest Blob = {largest_blob}"
    )
    print(
        f"Residue Pixels = {residue_pixels}"
    )
    print("--------------------")

    return coverage, largest_blob

# =====================================
# WAIT FOR ARDUINO
# =====================================

def wait_for_message(
    target,
    timeout=60
):

    start_time = time.time()

    while True:

        if (
            time.time() -
            start_time
            >
            timeout
        ):
            print(
                f"Timeout Waiting For {target}"
            )
            return False

        if arduino.in_waiting:

            msg = (
                arduino.readline()
                .decode(
                    errors="ignore"
                )
                .strip()
            )

            print(
                "Arduino:",
                msg
            )

            if msg == target:
                return True

# =====================================
# INITIAL CHECK @ 0°
# =====================================

print(
    "\nChecking Load At 0 Degrees..."
)

coverage, blob = analyze_frame()

if (
    coverage < INITIAL_LOAD_THRESHOLD
    and
    blob < BLOB_THRESHOLD
):

    print(
        "\nNo Material Present"
    )

    cap.release()

    arduino.close()

    exit()

print(
    "\nMaterial Present"
)

# =====================================
# RAISE BED
# =====================================

print(
    "\nSending RAISE_BED..."
)

arduino.write(
    b"RAISE_BED\n"
)

if not wait_for_message(
    "BED_UP_DONE"
):
    cap.release()
    arduino.close()
    exit()

# =====================================
# DUMP TIME
# =====================================

print(
    "\nWaiting 10 Seconds..."
)

time.sleep(10)

# =====================================
# MAIN LOOP
# =====================================

while True:

    print(
        "\nChecking Residue At 70 Degrees..."
    )

    coverage, blob = analyze_frame()

    residue_present = False

    if (
        coverage >
        COVERAGE_THRESHOLD
    ):
        residue_present = True

    if (
        blob >
        BLOB_THRESHOLD
    ):
        residue_present = True

    # -------------------------
    # SCRAPE REQUIRED
    # -------------------------

    if residue_present:

        print(
            "\nResidue Found -> SCRAPE"
        )

        arduino.write(
            b"SCRAPE\n"
        )

        if not wait_for_message(
            "SCRAPER_DONE"
        ):
            cap.release()
            arduino.close()
            exit()

        print(
            "\nRechecking Immediately..."
        )

        continue

    # -------------------------
    # BED CLEAN
    # -------------------------

    print(
        "\nBed Clean"
    )

    print(
        "\nSending LOWER_BED..."
    )

    arduino.write(
        b"LOWER_BED\n"
    )

    if not wait_for_message(
        "SYSTEM_COMPLETE"
    ):
        cap.release()
        arduino.close()
        exit()

    break

# =====================================
# SHUTDOWN
# =====================================

cap.release()

arduino.close()

print(
    "\nProcess Finished"
)