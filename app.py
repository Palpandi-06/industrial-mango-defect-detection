from flask import Flask, render_template, request
from ultralytics import YOLO
import cv2
import os
import base64
import numpy as np
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)

# --------------------------------------------------
# FOLDERS
# --------------------------------------------------

UPLOAD_FOLDER = "static/uploads"
PRED_FOLDER = "static/predicted"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PRED_FOLDER, exist_ok=True)

# --------------------------------------------------
# LOAD MODEL
# --------------------------------------------------

model = YOLO("best.pt")

# --------------------------------------------------
# HISTORY
# --------------------------------------------------

history = []

# --------------------------------------------------
# HOME
# --------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# --------------------------------------------------
# PREDICT
# --------------------------------------------------

@app.route("/predict", methods=["POST"])
def predict():

    image_filename = None

    # ==========================================
    # WEBCAM IMAGE
    # ==========================================

    captured_image = request.form.get("captured_image")

    if captured_image:

        image_data = captured_image.split(",")[1]

        image_bytes = base64.b64decode(image_data)

        np_arr = np.frombuffer(
            image_bytes,
            np.uint8
        )

        image = cv2.imdecode(
            np_arr,
            cv2.IMREAD_COLOR
        )

        image_filename = (
            "webcam_" +
            datetime.now().strftime("%Y%m%d_%H%M%S") +
            ".jpg"
        )

        image_path = os.path.join(
            UPLOAD_FOLDER,
            image_filename
        )

        cv2.imwrite(
            image_path,
            image
        )

    # ==========================================
    # FILE UPLOAD
    # ==========================================

    else:

        if "image" not in request.files:
            return "No image uploaded"

        file = request.files["image"]

        if file.filename == "":
            return "No image selected"

        image_filename = secure_filename(
            file.filename
        )

        image_path = os.path.join(
            UPLOAD_FOLDER,
            image_filename
        )

        file.save(image_path)

    # ==========================================
    # YOLO PREDICTION
    # ==========================================

    results = model.predict(
        source=image_path,
        conf=0.25,
        verbose=False
    )

    result = results[0]

    # ==========================================
    # SAVE ANNOTATED IMAGE
    # ==========================================

    annotated_image = result.plot()

    pred_path = os.path.join(
        PRED_FOLDER,
        image_filename
    )

    cv2.imwrite(
        pred_path,
        annotated_image
    )

    # ==========================================
    # COUNTERS
    # ==========================================

    defect_count = 0
    fresh_count = 0

    highest_confidence = 0

    detections = []

    # ==========================================
    # DETECTION LOOP
    # ==========================================

    for idx, box in enumerate(result.boxes):

        cls = int(box.cls[0])

        class_name = model.names[cls]

        conf = round(
            float(box.conf[0]) * 100,
            2
        )

        if conf > highest_confidence:
            highest_confidence = conf

        if class_name.lower() == "defect":
            defect_count += 1

        elif class_name.lower() == "fresh":
            fresh_count += 1

        detections.append({
            "id": idx + 1,
            "class": class_name.capitalize(),
            "confidence": conf
        })

    # ==========================================
    # TOTAL MANGOES
    # ==========================================

    total_mangoes = (
        defect_count +
        fresh_count
    )

    # ==========================================
    # STATUS
    # ==========================================

    if defect_count > 0:
        classification = "Defected Mango Batch"
    else:
        classification = "Fresh Mango Batch"

    # ==========================================
    # GRADE
    # ==========================================

    if defect_count == 0:

        grade = "Grade A"
        grade_color = "#27AE60"

    elif defect_count == 1:

        grade = "Grade B"
        grade_color = "#F1C40F"

    elif defect_count == 2:

        grade = "Grade C"
        grade_color = "#E67E22"

    else:

        grade = "Grade D"
        grade_color = "#E74C3C"

    # ==========================================
    # TIMESTAMP
    # ==========================================

    timestamp = datetime.now().strftime(
        "%d-%m-%Y %H:%M:%S"
    )

    # ==========================================
    # HISTORY
    # ==========================================

    history.insert(
        0,
        {
            "time": timestamp,
            "result": classification
        }
    )

    if len(history) > 10:
        history.pop()

    # ==========================================
    # RENDER
    # ==========================================

    return render_template(
        "result.html",

        result=classification,

        original_image=f"uploads/{image_filename}",

        image=f"predicted/{image_filename}",

        total_mangoes=total_mangoes,

        fresh_count=fresh_count,

        defect_count=defect_count,

        confidence=round(
            highest_confidence,
            2
        ),

        grade=grade,

        grade_color=grade_color,

        timestamp=timestamp,

        detections=detections,

        history=history
    )


# --------------------------------------------------
# RUN
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)