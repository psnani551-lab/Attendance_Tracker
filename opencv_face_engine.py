import cv2
import os
import numpy as np
import json
from config import Config
from database import StudentDatabase
from excel_handler import add_attendance_entry

class OpenCVFaceEngine:
    def __init__(self):
        self.cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(self.cascade_path)
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.model_path = os.path.join(Config.DATABASE_FOLDER, "lbph_model.yml")
        self.label_map_path = os.path.join(Config.DATABASE_FOLDER, "label_map.json")
        self.labels_to_ids = {} # { "1": "24054-EC-001" }

    def preprocess_image(self, img_gray):
        """Normalize lighting and contrast for better recognition"""
        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        return clahe.apply(img_gray)

    def train(self, registration_dir="registration_images"):
        print("🔍 Starting training phase (with CLAHE)...")
        faces = []
        labels = []
        self.labels_to_ids = {}
        current_id = 0

        if not os.path.exists(registration_dir):
            print(f"❌ Registration directory {registration_dir} not found.")
            return False

        for folder_name in sorted(os.listdir(registration_dir)):
            folder_path = os.path.join(registration_dir, folder_name)
            if not os.path.isdir(folder_path):
                continue

            student_id = folder_name
            current_id += 1
            self.labels_to_ids[str(current_id)] = student_id
            
            print(f"📁 Processing images for ID: {student_id}")
            for img_name in os.listdir(folder_path):
                if not img_name.lower().endswith(('.png', '.jpg', '.jpeg')):
                    continue
                
                img_path = os.path.join(folder_path, img_name)
                img = cv2.imread(img_path)
                if img is None: continue
                
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                # Improve detection by tuning parameters
                detections = self.face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=6, minSize=(30, 30))
                
                for (x, y, w, h) in detections:
                    face_roi = gray[y:y+h, x:x+w]
                    # Apply normalization
                    normalized_face = self.preprocess_image(face_roi)
                    faces.append(normalized_face)
                    labels.append(current_id)
        
        if not faces:
            print("❌ No faces found for training.")
            return False

        print(f"⚙️ Training on {len(faces)} normalized samples...")
        self.recognizer.train(faces, np.array(labels))
        self.recognizer.save(self.model_path)
        
        with open(self.label_map_path, 'w') as f:
            json.dump(self.labels_to_ids, f)
            
        print(f"✅ Training complete. Model saved to {self.model_path}")
        return True

    def load(self):
        if os.path.exists(self.model_path) and os.path.exists(self.label_map_path):
            try:
                self.recognizer.read(self.model_path)
                with open(self.label_map_path, 'r') as f:
                    self.labels_to_ids = json.load(f)
                return True
            except Exception as e:
                print(f"⚠️ Error loading model: {e}")
        return False

    def recognize_live(self):
        if not self.load():
            print("❌ Model not found. Training first...")
            if not self.train():
                return
        
        db = StudentDatabase()
        cap = cv2.VideoCapture(0)
        print("📸 Camera active. Press 'q' to exit.")

        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            # Use same detection parameters as training
            faces = self.face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=6, minSize=(30, 30))
            
            for (x, y, w, h) in faces:
                face_roi = gray[y:y+h, x:x+w]
                normalized_face = self.preprocess_image(face_roi)
                idx, distance = self.recognizer.predict(normalized_face)
                
                # Normalize confidence: 0 (poor) to 100 (perfect)
                # LBPH distance: 0 is perfect, >100 is usually poor
                confidence = max(0, min(100, int(100 * (1 - distance / 100))))
                
                if confidence > Config.REQUIRED_CONFIDENCE_PERCENT: # Default 60% from config
                    student_id = self.labels_to_ids.get(str(idx), "Unknown")
                    student_info = db.get_student(student_id)
                    name = student_info['student_name'] if student_info else student_id
                    
                    # Automated Attendance Integration
                    success, msg = add_attendance_entry(student_id, name)
                    if success:
                        print(f"✅ Attendance marked for {name} (Conf: {confidence}%)")
                    
                    color = (0, 255, 0)
                    label = f"{name} ({confidence}%)"
                else:
                    label = f"Unknown ({confidence}%)"
                    color = (0, 0, 255)
                
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                cv2.putText(frame, label, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
                
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                cv2.putText(frame, label, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
            
            cv2.imshow('Live Face Recognition (OpenCV)', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    engine = OpenCVFaceEngine()
    if not engine.load():
        engine.train()
    engine.recognize_live()
