"""
Bulk Student Registration from Image Folders
For testing/initial setup - processes images in registration_images/ID/
"""
import os
import re
import json
import face_recognition
import numpy as np
from datetime import datetime
from config import Config

# Folder containing student subfolders (each named with Student ID)
REG_DIR = "registration_images"


def load_database():
    """Load database safely - compatible with database.py structure"""
    print("Loading from absolute path:", os.path.abspath(Config.DATABASE_PATH))
    os.makedirs(os.path.dirname(Config.DATABASE_PATH), exist_ok=True)  # Ensure student_data folder exists

    if not os.path.exists(Config.DATABASE_PATH):
        print(f"📁 No database found. Creating new one at {Config.DATABASE_PATH}")
        return {"students": {}, "metadata": {"total_students": 0, "total_recognitions": 0}}

    try:
        with open(Config.DATABASE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Ensure required keys exist
        data.setdefault("students", {})
        data.setdefault("metadata", {"total_students": 0, "total_recognitions": 0})
        return data
    except Exception as e:
        print(f"❌ Error loading database: {e}")
        print("Starting with empty database.")
        return {"students": {}, "metadata": {"total_students": 0, "total_recognitions": 0}}


def save_database(db):
    """Save database with updated metadata"""
    print("Saving to absolute path:", os.path.abspath(Config.DATABASE_PATH))
    try:
        db["metadata"]["total_students"] = len(db["students"])
        db["metadata"]["last_updated"] = datetime.now().isoformat()
        
        with open(Config.DATABASE_PATH, "w", encoding="utf-8") as f:
            json.dump(db, f, indent=4, ensure_ascii=False)
        print(f"✅ Database saved: {Config.DATABASE_PATH}")
    except Exception as e:
        print(f"❌ Failed to save database: {e}")


def register_from_images():
    print("\n" + "="*70)
    print("    BULK STUDENT REGISTRATION FROM IMAGES")
    print("="*70)
    print(f" Source folder: ./{REG_DIR}/")
    print(f" Expected format: {REG_DIR}/<Student-ID>/photo1.jpg")
    print(f" Student ID must match: {Config.STUDENT_ID_EXAMPLE}")
    print("="*70)

    # Auto-create registration folder if missing
    if not os.path.exists(REG_DIR):
        print(f"⚠️  Folder '{REG_DIR}' not found — creating it now.")
        os.makedirs(REG_DIR, exist_ok=True)
        print(f"✅ Created {REG_DIR}/")
        print(f"   Place student folders inside and run again.")
        return

    db = load_database()
    students = db["students"]

    registered_count = 0
    skipped_count = 0

    # Process each subfolder
    for folder_name in sorted(os.listdir(REG_DIR)):
        student_path = os.path.join(REG_DIR, folder_name)

        if not os.path.isdir(student_path):
            continue

        student_id = folder_name.strip()

        # Validate Student ID format
        if not re.match(Config.STUDENT_ID_PATTERN, student_id):
            print(f"❌ Skipping invalid folder name: '{student_id}'")
            print(f"    Must match pattern: {Config.STUDENT_ID_EXAMPLE}")
            skipped_count += 1
            continue

        print(f"\n📂 Processing → {student_id}")

        # Check if already registered
        existing_name = students.get(student_id, {}).get("student_name", "")
        if existing_name:
            print(f"   Already registered: {existing_name}")
            choice = input("   Overwrite with new images? (y/N): ").strip().lower()
            if choice != 'y':
                print("   Skipped.")
                skipped_count += 1
                continue

        # Find image files
        image_files = [f for f in os.listdir(student_path)
                       if f.lower().endswith((".jpg", ".jpeg", ".png", ".bmp"))]

        if not image_files:
            print("   No supported images found. Skipping.")
            skipped_count += 1
            continue

        print(f"   Found {len(image_files)} image(s)")

        valid_encodings = []

        for img_file in image_files:
            img_path = os.path.join(student_path, img_file)
            try:
                image = face_recognition.load_image_file(img_path)
                encodings = face_recognition.face_encodings(image)

                if len(encodings) == 0:
                    print(f"   ⚠️  {img_file} → No face detected")
                elif len(encodings) > 1:
                    print(f"   ⚠️  {img_file} → Multiple faces ({len(encodings)}) → Using first")
                    valid_encodings.append(encodings[0])
                else:
                    valid_encodings.append(encodings[0])
                    print(f"   ✓ {img_file} → Face detected")

            except Exception as e:
                print(f"   ❌ {img_file} → Error: {e}")

        # Require minimum valid faces
        if len(valid_encodings) < 3:
            print(f"❌ Only {len(valid_encodings)} valid face(s) — need at least 3")
            print("   Add more clear, front-facing photos.")
            skipped_count += 1
            continue

        # Prompt for name
        name_prompt = f"Enter name for {student_id}"
        if existing_name:
            name_prompt += f" (current: {existing_name})"
        name_prompt += ": "
        student_name = input(f"   {name_prompt}").strip()
        if not student_name:
            student_name = existing_name or "Unknown Student"

        # Compute primary encoding (average)
        primary_encoding = np.mean(valid_encodings, axis=0)

        # Save top N samples for future ML adaptation
        sample_encodings = valid_encodings[:Config.SAMPLE_ENCODINGS_COUNT]

        # Build full student record
        students[student_id] = {
            "student_id": student_id,
            "student_name": student_name.title(),
            "primary_encoding": primary_encoding.tolist(),
            "sample_encodings": [enc.tolist() for enc in sample_encodings],
            "registration_date": datetime.now().isoformat(),
            "recognition_count": students.get(student_id, {}).get("recognition_count", 0),
            "last_recognition_date": students.get(student_id, {}).get("last_recognition_date"),
            "metadata": {
                "face_samples": len(valid_encodings),
                "source": "bulk_image_registration",
                "last_updated": datetime.now().isoformat()
            }
        }

        registered_count += 1
        print(f"✅ Registered: {student_name.title()} ({student_id})")
        print(f"    → Used {len(valid_encodings)} face samples")

    # Final Summary
    print("\n" + "="*70)
    print(" REGISTRATION SUMMARY")
    print("="*70)
    if os.path.exists(REG_DIR):
        print(f" Processed folders : {len([d for d in os.listdir(REG_DIR) if os.path.isdir(os.path.join(REG_DIR, d))])}")
    else:
        print(" Processed folders : 0")
    print(f" Successfully registered : {registered_count}")
    print(f" Skipped/invalid         : {skipped_count}")
    print(f" Total in database       : {len(students)}")

    if registered_count > 0:
        save_database(db)
        print(f"\n🎉 All changes saved to database!")
    else:
        print(f"\nℹ️  No changes made to database.")

    print("="*70)


if __name__ == "__main__":
    register_from_images()