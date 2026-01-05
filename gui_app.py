import tkinter as tk
import customtkinter as ctk
import cv2
from PIL import Image, ImageTk
import os
import threading
from datetime import datetime
from config import Config
from database import StudentDatabase
from opencv_face_engine import OpenCVFaceEngine
from excel_handler import get_today_attendance_count, add_attendance_entry

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class AttendanceGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(f"{Config.APP_NAME} v{Config.VERSION}")
        self.geometry("1100x700")

        # Initialize State
        self.db = StudentDatabase()
        self.engine = OpenCVFaceEngine()
        self.cap = None
        self.running = False
        self.current_frame = None

        # --- Layout ---
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        self.logo_label = ctk.CTkLabel(self.sidebar, text="Attendance\nSystem", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.pack(pady=30)

        self.btn_home = ctk.CTkButton(self.sidebar, text="Dashboard", command=self.show_home)
        self.btn_home.pack(pady=10, padx=20)

        self.btn_attendance = ctk.CTkButton(self.sidebar, text="Start Recognition", command=self.start_camera)
        self.btn_attendance.pack(pady=10, padx=20)

        self.btn_stop = ctk.CTkButton(self.sidebar, text="Stop Camera", command=self.stop_camera, state="disabled")
        self.btn_stop.pack(pady=10, padx=20)

        self.btn_exit = ctk.CTkButton(self.sidebar, text="Exit", fg_color="transparent", border_width=2, command=self.on_closing)
        self.btn_exit.pack(side="bottom", pady=20, padx=20)

        # Main Area
        self.main_view = ctk.CTkFrame(self, corner_radius=15, fg_color="transparent")
        self.main_view.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_view.grid_columnconfigure(0, weight=1)
        self.main_view.grid_rowconfigure(1, weight=1)

        # Top Header Bar
        self.header = ctk.CTkFrame(self.main_view, height=100)
        self.header.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        
        self.stat_total = ctk.CTkLabel(self.header, text=f"Total Students: {self.db.get_student_count()}", font=ctk.CTkFont(size=14))
        self.stat_total.pack(side="left", padx=40, pady=20)

        self.stat_marked = ctk.CTkLabel(self.header, text=f"Marked Today: {get_today_attendance_count()}", font=ctk.CTkFont(size=14))
        self.stat_marked.pack(side="left", padx=40, pady=20)

        # Camera Display
        self.cam_container = ctk.CTkFrame(self.main_view, fg_color="#1a1a1a", corner_radius=10)
        self.cam_container.grid(row=1, column=0, sticky="nsew")
        
        self.video_label = ctk.CTkLabel(self.cam_container, text="Camera Offline", text_color="gray")
        self.video_label.pack(expand=True, fill="both")

        # Right Log Panel
        self.log_panel = ctk.CTkTextbox(self.main_view, width=250, corner_radius=10)
        self.log_panel.grid(row=1, column=1, sticky="nsew", padx=(20, 0))
        self.log_panel.insert("0.0", "--- Activity Log ---\n")

        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def show_home(self):
        self.log_message("Navigated to Dashboard")

    def log_message(self, msg):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_panel.insert("end", f"[{timestamp}] {msg}\n")
        self.log_panel.see("end")

    def start_camera(self):
        if not self.running:
            self.running = True
            self.btn_attendance.configure(state="disabled")
            self.btn_stop.configure(state="normal")
            self.log_message("Starting camera...")
            
            if not self.engine.load():
                self.log_message("Training model...")
                self.engine.train()
                
            self.cap = cv2.VideoCapture(0)
            self.thread = threading.Thread(target=self.update_loop, daemon=True)
            self.thread.start()

    def stop_camera(self):
        self.running = False
        if self.cap:
            self.cap.release()
        self.btn_attendance.configure(state="normal")
        self.btn_stop.configure(state="disabled")
        self.video_label.configure(image=None, text="Camera Offline")
        self.log_message("Camera stopped.")

    def update_loop(self):
        while self.running:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            # Recognition Logic
            overlay_frame = self.process_frame(frame)
            
            # Convert to displayable format
            img = cv2.cvtColor(overlay_frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(img)
            
            # Resize logic to fit label comfortably
            w, h = self.video_label.winfo_width(), self.video_label.winfo_height()
            if w > 10 and h > 10:
                img = img.resize((w, h), Image.Resampling.LANCZOS)
            
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(w, h))
            
            self.video_label.configure(image=ctk_img, text="")
            self.update_idletasks()

    def process_frame(self, frame):
        """Recognition engine integration with UI logging"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.engine.face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=6, minSize=(30, 30))
        
        for (x, y, w, h) in faces:
            face_roi = gray[y:y+h, x:x+w]
            normalized_face = self.engine.preprocess_image(face_roi)
            idx, distance = self.engine.recognizer.predict(normalized_face)
            
            confidence = max(0, min(100, int(100 * (1 - distance / 100))))
            
            if confidence > Config.REQUIRED_CONFIDENCE_PERCENT:
                student_id = self.engine.labels_to_ids.get(str(idx), "Unknown")
                student_info = self.db.get_student(student_id)
                name = student_info['student_name'] if student_info else student_id
                
                success, msg = add_attendance_entry(student_id, name)
                if success:
                    self.log_message(f"✅ Marked: {name} ({confidence}%)")
                    self.update_stats()
                
                color = (0, 255, 0)
                label = f"{name} ({confidence}%)"
            else:
                label = f"Unknown ({confidence}%)"
                color = (0, 0, 255)
            
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            cv2.putText(frame, label, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        return frame

    def update_stats(self):
        self.stat_marked.configure(text=f"Marked Today: {get_today_attendance_count()}")

    def on_closing(self):
        self.running = False
        if self.cap:
            self.cap.release()
        self.destroy()

if __name__ == "__main__":
    app = AttendanceGUI()
    app.mainloop()
