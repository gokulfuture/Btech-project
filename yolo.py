import time
import cv2
from ultralytics import YOLO
import pytesseract
import os

import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'C:/Program Files/Tesseract-OCR/tesseract.exe'

# Load your trained YOLOv8 model
model = YOLO("best.pt") 

# Open a video capture device (0 is the default webcam)
cap = cv2.VideoCapture(0)

# Ensure a directory to save images
os.makedirs("detected_plates", exist_ok=True)

# Store detected plate texts to avoid duplicates
detected_plates = set()

# Video writer setup
frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fourcc = cv2.VideoWriter_fourcc(*'avc1')  # Use avc1 codec
output_file = "video.mp4"
out = cv2.VideoWriter(output_file, fourcc, 30, (frame_width, frame_height))  # 30 FPS

# Check if the webcam is opened
if not cap.isOpened():
    print("Error: Could not open video capture.")
    exit()

# Start a timer for 10 seconds
start_time = time.time()

while True:
    ret, frame = cap.read()
    if not ret:
        print("Error: Failed to capture frame.")
        break

    # Perform detection
    results = model.predict(frame, conf=0.5)  

    # Loop through each detection
    for box in results[0].boxes:  # Access detected bounding boxes
        # Get bounding box coordinates
        x1, y1, x2, y2 = map(int, box.xyxy[0])  # Convert to integer
        cropped_plate = frame[y1:y2, x1:x2]     # Crop the detected area

        # Use Tesseract OCR to extract text
        gray_plate = cv2.cvtColor(cropped_plate, cv2.COLOR_BGR2GRAY)  # Convert to grayscale for better OCR accuracy
        extracted_text = pytesseract.image_to_string(gray_plate, config='--psm 7').strip()

        # Check if the plate text is already detected
        if extracted_text and extracted_text not in detected_plates:
            detected_plates.add(extracted_text)
            file_name = f"detected_plates/plate_{extracted_text.replace(' ', '_')}.png"
            cv2.imwrite(file_name, cropped_plate)
            print(f"Saved: {file_name} (Text: {extracted_text})")

    # Visualize results on the frame
    annotated_frame = results[0].plot()

    # Write the annotated frame to the video file
    out.write(annotated_frame)

    # Display the frame
    cv2.imshow("YOLOv8 Real-Time Detection", annotated_frame)

    # Exit the loop when 'q' is pressed or after 10 seconds
    if cv2.waitKey(1) & 0xFF == ord('q') or (time.time() - start_time) > 10:
        break

# Release resources
cap.release()
out.release()
cv2.destroyAllWindows()

print(f"Video saved as {output_file}")
