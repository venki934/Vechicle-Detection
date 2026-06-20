from paddleocr import PaddleOCR

# Initialize OCR
ocr = PaddleOCR(lang='en')  # GPU auto-detected if installed

# Define the actual path to your image
img_path = "C:/Users/Venkitesh/Desktop/Vehicle Detection System/uploads/testing1.jpg"

# Pass the variable, not the string "img_path"
result = ocr.predict(img_path)

# Print results
for line in result[0]:
    text = line[1][0]
    confidence = line[1][1]
    print(f"Detected: {text} (confidence: {confidence:.2f})")
