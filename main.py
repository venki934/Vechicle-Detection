from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from paddleocr import PaddleOCR
from email_service import send_alert_email

import sqlite3
import shutil
import os
import cv2
import traceback
import time
last_email_time = 0
EMAIL_COOLDOWN = 60  # seconds




conn = sqlite3.connect("helmet.db")
cursor = conn.cursor()

from ultralytics import YOLO

app = FastAPI()
ocr = PaddleOCR(
    lang='en',
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False
)

# ======================================================
# CORS SETTINGS
# ======================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ======================================================
# CREATE RESULTS FOLDER
# ======================================================

if not os.path.exists("results"):
    os.makedirs("results")



app.mount("/results", StaticFiles(directory="results"), name="results")

# ======================================================
# LOAD YOLO MODEL
# ======================================================

helmet_model = YOLO("models/helmet.pt")
plate_model = YOLO("models/number.pt")

print("YOLO MODEL LOADED ✅")

# ======================================================
# CREATE DATABASE
# ======================================================

conn = sqlite3.connect("helmet.db")

cursor = conn.cursor()

cursor.execute("""

CREATE TABLE IF NOT EXISTS officers (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    full_name TEXT,
    officer_id TEXT UNIQUE,
    email TEXT,
    phone TEXT,
    station TEXT,
    district TEXT,
    rank TEXT,
    department TEXT,
    password TEXT
)

""")

conn.commit()


print("DATABASE READY ✅")




cursor.execute("""
CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_number TEXT,
    owner_name TEXT,
    owner_email TEXT,
    violation TEXT,
    image_path TEXT,
    email_status TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()
conn.close()
print("Alert ready")

# ======================================================
# HOME API
# ======================================================

@app.get("/")
async def home():

    return {
        "message": "AI Helmet Detection Backend Running 🚀"
    }

# ======================================================
# REGISTER API
# ======================================================

@app.post("/register")
async def register(data: dict):

    try:

        conn = sqlite3.connect("helmet.db")

        cursor = conn.cursor()

        # CHECK EXISTING USER

        cursor.execute(
            "SELECT * FROM officers WHERE officer_id=?",
            (data["officer_id"],)
        )

        existing_user = cursor.fetchone()

        if existing_user:

            conn.close()

            return {
                "success": False,
                "message": "Officer ID Already Exists ❌"
            }

        # INSERT DATA

        cursor.execute("""

        INSERT INTO officers (

            full_name,
            officer_id,
            email,
            phone,
            station,
            district,
            rank,
            department,
            password

        )

        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)

        """, (

            data["full_name"],
            data["officer_id"],
            data["email"],
            data["phone"],
            data["station"],
            data["district"],
            data["rank"],
            data["department"],
            data["password"]

        ))

        conn.commit()

        conn.close()

        print("OFFICER REGISTERED ✅")

        return {
            "success": True,
            "message": "Officer Registered Successfully 🚀"
        }

    except Exception as e:

        print(e)

        return {
            "success": False,
            "message": "Registration Failed ❌"
        }
    




# ======================================================
# LOGIN API
# ======================================================

@app.post("/login")
async def login(data: dict):

    try:

        conn = sqlite3.connect("helmet.db")

        cursor = conn.cursor()

        cursor.execute("""

        SELECT * FROM officers

        WHERE officer_id=? AND password=?

        """, (

            data["officer_id"],
            data["password"]

        ))

        officer = cursor.fetchone()

        conn.close()

        # LOGIN SUCCESS

        if officer:

            return {
                "success": True,
                "message": "Login Successful ✅"
            }

        # LOGIN FAILED

        else:

            return {
                "success": False,
                "message": "Invalid Officer ID or Password ❌"
            }

    except Exception as e:

        print(e)

        return {
            "success": False,
            "message": "Login Failed ❌"
        }

# ======================================================
# VIEW ALL OFFICERS
# ======================================================

@app.get("/officers")
async def get_officers():

    conn = sqlite3.connect("helmet.db")

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM officers")

    officers = cursor.fetchall()

    conn.close()

    return {
        "officers": officers
    }






    
@app.post("/register_vehicle")
async def register_vehicle(data: dict):

    try:

        conn = sqlite3.connect("helmet.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM vehicles WHERE vehicle_number=?",
            (data["vehicle_number"],)
        )

        existing = cursor.fetchone()

        if existing:

            conn.close()

            return {
                "success": False,
                "message": "Vehicle Already Exists"
            }

        cursor.execute("""

        INSERT INTO vehicles (

            vehicle_number,
            owner_name,
            phone,
            email,
            address

        )

        VALUES (?, ?, ?, ?, ?)

        """, (

            data["vehicle_number"],
            data["owner_name"],
            data["phone"],
            data["email"],
            data["address"]

        ))

        conn.commit()
        conn.close()

        return {
            "success": True,
            "message": "Vehicle Registered Successfully"
        }

    except Exception as e:

        print(e)

        return {
            "success": False,
            "message": "Registration Failed"
        }
    


@app.get("/vehicles")
async def get_vehicles():

    conn = sqlite3.connect("helmet.db")

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM vehicles")

    vehicles = cursor.fetchall()

    conn.close()

    return {
        "vehicles": vehicles
    }

# ======================================================
# AI DETECTION API
# ======================================================
# ======================================================
# AI DETECTION API
# ======================================================
@app.post("/detect")
async def detect(file: UploadFile = File(...)):
    print("DETECT API CALLED")
    try:

        # ======================================================
        # SAVE IMAGE
        # ======================================================
        input_path = f"results/{file.filename}"

        with open(input_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # ======================================================
        # READ IMAGE
        # ======================================================
        image = cv2.imread(input_path)
        if image is None:
            return {
              "success": False,
              "message": "Failed to read image"
    }

        # ======================================================
        # RUN MODELS
        # ======================================================
        helmet_results = helmet_model(image)
        plate_results = plate_model(image, imgsz=1280)

        print("Image shape:", image.shape)
        print("Plate detections:", len(plate_results[0].boxes))

        # copy for drawing
        annotated_frame = image.copy()

        # default values
        violation = False
        plate_found = False
        detected_objects = []

        plate_number = None
        owner = None

        # ======================================================
        # HELMET DETECTION
        # ======================================================
        names = helmet_model.names

        for box in helmet_results[0].boxes:

            cls = int(box.cls[0])
            class_name = names[cls]

            detected_objects.append(class_name)

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

            cv2.putText(
                annotated_frame,
                class_name,
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            if "without" in class_name.lower() or "no" in class_name.lower():
                violation = True

        # ======================================================
        # NUMBER PLATE + OCR + DB
        # ======================================================
        if violation:
         for box in plate_results[0].boxes:

            plate_found = True

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            # draw box
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (255, 0, 0), 2)

            cv2.putText(
                annotated_frame,
                "Number Plate",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 0, 0),
                2
            )

            # crop plate
            h, w = image.shape[:2]

            x1 = max(0, x1)
            y1 = max(0, y1)
            x2 = min(w, x2)
            y2 = min(h, y2)

            plate_crop = image[y1:y2, x1:x2]

            if plate_crop.size == 0:
                print("Invalid plate crop")
                continue
            print("Plate Crop Shape:", plate_crop.shape)

            cv2.imwrite("results/debug_plate.jpg", plate_crop)

            # =========================
            # OCR PROCESS
            # =========================
            # gray = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY)

            # gray = cv2.resize(gray, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)

            # gray = cv2.GaussianBlur(gray, (3, 3), 0)

            # thresh = cv2.adaptiveThreshold(
            #     gray,
            #     255,
            #     cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            #     cv2.THRESH_BINARY,
            #     11,
            #     2
            # )
            plate_resized = cv2.resize(
            plate_crop,
            None,
            fx=4,
            fy=4,
            interpolation=cv2.INTER_CUBIC
)       
            # result = ocr.ocr(plate_resized)
            # try:
            #     result = ocr.ocr(plate_crop)
            #     print("OCR SUCCESS")
            #     print(result)
            # except Exception as e:
            #     print("OCR ERROR:", e)
            #     raise
            import traceback
            try:
                print("Before OCR")

                result = ocr.ocr(plate_crop)

                print("After OCR")
                print(result)

            except Exception:
                print("FULL OCR ERROR")
                traceback.print_exc()
                raise   
            plate_number = ""   
            if result:
                plate_number = "".join(result[0]["rec_texts"])  
            plate_number = plate_number.replace("-", "")
            plate_number = plate_number.replace(" ", "")
            plate_number = plate_number.upper() 
            print("OCR Plate:", plate_number)


        print("Plate Found:", plate_found)  
        if violation and plate_number:
        
            conn = sqlite3.connect("helmet.db")
            cursor = conn.cursor()  
            cursor.execute("""
            SELECT * FROM vehicles
            WHERE vehicle_number=?
            """, (plate_number,))   
            owner = cursor.fetchone()   
                
            print("Owner Details:", owner)  

              
      # ======================================================
# SAVE RESULT IMAGE
# ======================================================
        timestamp = int(time.time())
        
        output_filename = f"result_{timestamp}.jpg"
        
        output_path = os.path.join(
        
            output_filename
)

        print("Saving image to:", output_path)

        saved = cv2.imwrite(output_path, annotated_frame)

        print("Image Saved:", saved)

        image_url = f"http://127.0.0.1:8000/results/{output_filename}"

        # ======================================================
        # SAVE ALERT TO DATABASE
        # ======================================================

        if violation and owner:
            print("BEFORE INSERT")
            cursor.execute("""
                INSERT INTO alerts (
                    vehicle_number,
                    owner_name,
                    owner_email,
                    violation,
                    image_path,
                    email_status
                ) VALUES (?, ?, ?, ?, ?, ?)
            """, (
                plate_number,
                owner[2],
                owner[4],
                "No Helmet",
                output_path,
                "Pending"
            ))
            print("AFTER INSERT")
            conn.commit()
            print("ALERT SEND TO DATABASE")
            

        # ======================================================
        # EMAIL ALERT
        # ======================================================

        global last_email_time

        current_time = time.time()

        email_status = "Not Sent"

        if violation and owner:
        
            if current_time - last_email_time > EMAIL_COOLDOWN:
            
                success = send_alert_email(
                    owner[4],
                    plate_number,
                    output_path
                )

                if success:
                
                    email_status = "Sent"
                    last_email_time = current_time

                    print("EMAIL SENT SUCCESSFULLY ✅")

                    cursor.execute("""
                        UPDATE alerts
                        SET email_status = ?
                        WHERE vehicle_number = ? AND image_path = ?
                        """, (
                            email_status,
                            plate_number,
                            output_path
                        ))

                    conn.commit()
                     

                else:
                
                    email_status = "Failed"
                  

                    cursor.execute("""
                    UPDATE alerts
                    SET email_status = ?
                    WHERE vehicle_number = ? AND image_path = ?
                    """, (
                        email_status,
                        plate_number,
                        output_path
                    ))

                    conn.commit()
            else:
            
                print("Cooldown active, email not sent")

        # ======================================================
        # OWNER DATA
        # ======================================================

        owner_data = None

        if owner:
        
            owner_data = {
                "vehicle_number": owner[1],
                "owner_name": owner[2],
                "phone": owner[3],
                "email": owner[4],
                "address": owner[5]
            }

        print("RESULT IMAGE URL:", image_url)

        # ======================================================
        # RETURN RESPONSE
        # ======================================================
        conn.close()
        return {
            "success": True,
            "violation": violation,
            "plate_found": plate_found,
            "plate_number": plate_number,
            "owner_details": owner_data,
            "detected_objects": detected_objects,
            "result_image": image_url
        }

    except Exception as e:
        
            print("ERROR:", e)

            return {
                "success": False,
                "message": str(e)
            }