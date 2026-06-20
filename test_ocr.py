from ultralytics import YOLO
from paddleocr import PaddleOCR
import cv2

# Load trained plate model
plate_model = YOLO("models/plate1_best.pt")

# Load PaddleOCR
ocr = PaddleOCR(
    lang='en',
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False
)

# Load image
image = cv2.imread(
    r"C:\Users\Venkitesh\Desktop\Vehicle Detection System\uploads\bike1.jpg"
)

if image is None:
    print("Image not found!")
    exit()

# Detect number plate
results = plate_model(image)

if len(results[0].boxes) == 0:
    print("No number plate detected!")
    exit()

for box in results[0].boxes:

    x1, y1, x2, y2 = map(int, box.xyxy[0])

    # Add padding
    padding = 15

    x1 = max(0, x1 - padding)
    y1 = max(0, y1 - padding)
    x2 = min(image.shape[1], x2 + padding)
    y2 = min(image.shape[0], y2 + padding)

    # Crop plate
    plate_crop = image[y1:y2, x1:x2]

    cv2.imwrite("plate_crop.jpg", plate_crop)

    # Grayscale
    gray = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY)

    # Resize
    gray = cv2.resize(
        gray,
        None,
        fx=4,
        fy=4,
        interpolation=cv2.INTER_CUBIC
    )

    # Blur
    gray = cv2.GaussianBlur(gray, (3, 3), 0)

    # Adaptive threshold
    thresh = cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        11,
        2
    )

    cv2.imwrite("processed_plate.jpg", thresh)

    # PaddleOCR
    result = ocr.predict("processed_plate.jpg")

    print("\nOCR Results:")
    print(result)

    plate_number = ""

    for item in result:

        if "rec_texts" in item:

            texts = item["rec_texts"]
            scores = item["rec_scores"]

            for text, score in zip(texts, scores):

                print("Text:", text)
                print("Confidence:", score)

                plate_number += text

    plate_number = plate_number.replace(" ", "")
    plate_number = plate_number.upper()

    print("\nDetected Plate Number:", plate_number)

print("\nSaved Files:")
print("plate_crop.jpg")
print("processed_plate.jpg")


