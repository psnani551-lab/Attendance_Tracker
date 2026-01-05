# 🎓 Attendance Tracking System v0.2

An intelligent, facial recognition-based attendance management solution designed for modern educational and corporate environments. This system automates attendance marking using computer vision, eliminating manual roll-calls and paper-based tracking.

---

## 🚀 Key Features

*   **Real-Time Face Recognition**: Uses the optimized **LBPH (Local Binary Patterns Histograms)** algorithm for fast and reliable recognition.
*   **Premium Graphical UI**: A sleek, dark-themed dashboard built with **CustomTkinter** for a professional user experience.
*   **Automated Excel Reporting**: Generates weekly attendance sheets (`.xlsx`) automatically, organized by week number.
*   **Enhanced Accuracy**: Integrated **CLAHE** (Contrast Limited Adaptive Histogram Equalization) to normalize lighting conditions.
*   **Duplicate Prevention**: Smart cooldown (3s) and date-based checks ensure students aren't marked twice.
*   **Audio Feedback**: Confirms attendance verbally using text-to-speech.

---

## 🎨 User Interface Preview

The system features two interfaces:
1.  **Dashboard (GUI)**: Real-time camera feed, activity logs, and live statistics.
2.  **CLI (Terminal)**: A robust, emoji-enhanced command-line menu for headless or lightweight operation.

---

## 🛠️ Installation & Setup

### 1. Prerequisites
- Python 3.10 or 3.11
- Webcam (built-in or USB)

### 2. Install Dependencies
Run the included library installer to set up all necessary Python packages:
```bash
python3 libraries_installer.py
```

*Alternatively, install manually:*
```bash
pip install opencv-contrib-python customtkinter pillow pandas openpyxl pyttsx3
```

### 3. Run the Application
```bash
python3 main.py
```

---

## 📖 How to Use

### 1. Registration
Place student photos in the `registration_images/` folder organized by Student ID:
`registration_images/24054-EC-001/img1.jpg`, etc.
Then select **"Register Student"** from the main menu.

### 2. Marking Attendance
Choose **"Launch Premium GUI"** (Option 6) or **"Mark Attendance"** (Option 1) from the menu. The system will start detecting and recognizing faces in real-time.

---

## 📁 Project Structure

- `main.py`: Entry point and CLI menu.
- `gui_app.py`: The graphical dashboard.
- `opencv_face_engine.py`: Core recognition logic (LBPH + CLAHE).
- `database.py`: JSON-based student record management.
- `excel_handler.py`: High-level Excel report generation.
- `config.py`: Centralized system settings and thresholds.

---

## 🔮 Future Roadmap

- [ ] **v1.0**: ESP32-CAM hardware integration.
- [ ] **v2.0**: Machine Learning improvements (Adaptive Encodings).
- [ ] **v3.0**: Standalone WiFi system with Cloud Dashboard.

---

## 📜 Credits & License
Developed as an intelligent solution for automated attendance management.
**Author**: RNS268
**Status**: v0.2 - Live Camera & GUI Integration Complete.
