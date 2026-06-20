from ultralytics import YOLO
import cv2

model = YOLO("models/plate1_best.pt")

img = cv2.imread("testing.jpg")

results = model(img)

print("Detections:", len(results[0].boxes))