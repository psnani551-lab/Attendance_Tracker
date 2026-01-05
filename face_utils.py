"""
Attendance recognition from images in 'faces_to_scan/' folder
Matches faces against registered students in the database
Automatically clears the folder after processing for privacy
"""
import os
import json
import numpy as np
import face_recognition
from config import Config
from excel_handler import add_attendance_entry

FACES_DIR = "faces_to_scan"


def load_known_encodings():
    """Load primary face encodings from database (only primary_encoding used)"""
    if not os.path.exists(Config.DATABASE_PATH):
        print("Database file not found:", Config.DATABASE_PATH)
        return [], [], []

    try:
        with open(Config.DATABASE_PATH, "r", encoding="utf-8") as f:
            db = json.load(f)
        students = db.get("students", {})
    except Exception as e:
        print("Error loading database:", e)
        return [], [], []

    known_encodings = []
    known_names = []
    known_ids = []

    valid_count = 0
    for student_id, student in students.items():
        primary = student.get("primary_encoding")
        name = student.get("student_name", "Unknown")

        if primary and isinstance(primary, list) and len(primary) == 128:
            try:
                encoding = np.array(primary, dtype=np.float32)
                known_encodings.append(encoding)
                known_names.append(name)
                known_ids.append(student_id)
                valid_count += 1
            except Exception as e:
                print(f"Warning: Invalid encoding for {student_id}: {e}")
        else:
            print(f"Warning: Missing or invalid primary_encoding for {student_id}")

    if valid_count == 0:
        print("❌ No valid registered face encodings found.")
        print("   Register students first using the registration option.")
    else:
        print(f"Loaded {valid_count} registered student face(s).")

    return known_encodings, known_names, known_ids


def recognize_faces_from_images():
    """Main function: scan images, recognize faces, mark attendance, then clear folder"""
    print("\n" + "="*70)
    print("    FACE ATTENDANCE MODE (FROM IMAGES)")
    print("="*70)

    # Load known faces
    known_encodings, known_names, known_ids = load_known_encodings()

    if not known_encodings:
        input("\nPress Enter to return to menu...")
        return

    # Check for images
    if not os.path.exists(FACES_DIR):
        print(f"\nFolder not found: '{FACES_DIR}'")
        print("   Create the folder and place student photos inside.")
        input("\nPress Enter to return...")
        return

    image_files = [
        f for f in os.listdir(FACES_DIR)
        if f.lower().endswith((".jpg", ".jpeg", ".png", ".bmp"))
    ]

    if not image_files:
        print(f"\nNo images found in '{FACES_DIR}'")
        print("   Add photos of students and run again.")
        input("\nPress Enter to return...")
        return

    print(f"\nFound {len(image_files)} image(s) to process.\n")

    marked_count = 0
    unknown_count = 0

    # Process each image
    for img_name in image_files:
        print(f"Processing → {img_name}")
        img_path = os.path.join(FACES_DIR, img_name)

        try:
            image = face_recognition.load_image_file(img_path)
            face_locations = face_recognition.face_locations(image)
            face_encodings = face_recognition.face_encodings(image, face_locations)

            if not face_encodings:
                print("   No face detected")
                unknown_count += 1
                continue

            print(f"   {len(face_encodings)} face(s) detected")

            for i, enc in enumerate(face_encodings):
                distances = face_recognition.face_distance(known_encodings, enc)
                best_idx = np.argmin(distances)
                best_distance = distances[best_idx]

                if best_distance <= Config.RECOGNITION_THRESHOLD:
                    name = known_names[best_idx]
                    sid = known_ids[best_idx]
                    print(f"   Face {i+1}: ✅ {name} ({sid}) — Match confidence: {1-best_distance:.2%}")

                    success, msg = add_attendance_entry(sid, name)
                    if success:
                        print(f"   ✓ Attendance marked")
                        marked_count += 1
                    else:
                        print(f"   ✗ {msg}")
                else:
                    print(f"   Face {i+1}: ❌ Unknown person (confidence: {1-best_distance:.2%})")
                    unknown_count += 1

        except Exception as e:
            print(f"   Error reading image: {e}")

    # === AUTOMATIC CLEANUP ===
    print(f"\n" + "-"*70)
    print("CLEANING UP SCANNED IMAGES (Privacy Protection)")
    print("-"*70)
    try:
        deleted = 0
        for filename in os.listdir(FACES_DIR):
            file_path = os.path.join(FACES_DIR, filename)
            if os.path.isfile(file_path):
                os.remove(file_path)
                deleted += 1
        print(f"Deleted {deleted} image(s). '{FACES_DIR}' is now empty.")
    except Exception as e:
        print(f"Warning: Could not delete all files: {e}")
        print("   Please manually clear the folder.")

    # Final summary
    print(f"\n" + "="*70)
    print("ATTENDANCE SUMMARY")
    print("="*70)
    print(f"  Students successfully marked : {marked_count}")
    print(f"  Unknown or unmatched faces   : {unknown_count}")
    print(f"  Total images processed       : {len(image_files)}")
    print("="*70)

    input("\nPress Enter to return to main menu...")


if __name__ == "__main__":
    recognize_faces_from_images()