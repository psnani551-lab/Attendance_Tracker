"""
Main Program - Attendance Tracking System v0.2
Entry point for the complete system
"""

import os
import sys
from datetime import datetime
from config import Config
from database import StudentDatabase
from attendance import run_simulated_attendance_mode, quick_attendance_for_multiple
from excel_handler import (
    get_today_attendance_count,
    get_today_attendance_list,
    get_current_attendance_file_path,
)
from registration import register_from_images
from face_utils import recognize_faces_from_images
from opencv_face_engine import OpenCVFaceEngine


def clear_screen():
    """Clear the terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header(title: str = None):
    """Print formatted header"""
    clear_screen()
    print("\n")
    print("=" * 70)
    if title:
        print(f"  {title}".center(70))
    else:
        print(f"  🎓  {Config.APP_NAME} - Version {Config.VERSION}  🎓".center(70))
    print("=" * 70)
    print()


def print_footer():
    """Print formatted footer"""
    print()
    print("=" * 70)
    print()


def wait_for_enter():
    """Pause and wait for Enter"""
    input("\n  ⏎  Press Enter to continue...")


def create_required_folders():
    """Ensure required directories exist"""
    folders = [Config.DATABASE_FOLDER, Config.ATTENDANCE_FOLDER]
    for folder in folders:
        os.makedirs(folder, exist_ok=True)


def show_system_status():
    """Show database and attendance statistics"""
    print_header("📊  SYSTEM STATUS")

    db = StudentDatabase()
    stats = db.get_database_stats()

    print("  📁  DATABASE STATISTICS")
    print("  " + "-" * 50)
    print(f"     • Total Registered Students  :  {stats.get('total_students', 0)}")
    print(f"     • Total Recognitions         :  {stats.get('total_recognitions', 0)}")
    print(f"     • Recognitions Today         :  {stats.get('recognitions_today', 0)}")
    if stats.get('total_students', 0) > 0:
        avg = stats.get('avg_recognitions_per_student', 0)
        print(f"     • Average per Student        :  {avg:.1f}")

    print(f"\n  📅  TODAY'S ATTENDANCE")
    print("  " + "-" * 50)
    today_count = get_today_attendance_count()
    total_students = stats.get('total_students', 0)
    print(f"     • Students Marked Today      :  {today_count}")
    if total_students > 0:
        rate = (today_count / total_students) * 100
        print(f"     • Attendance Rate            :  {rate:.1f}%")

    recent = get_today_attendance_list()[-5:]
    if recent:
        print(f"\n  🕐  RECENT ENTRIES")
        print("  " + "-" * 50)
        for entry in recent:
            print(f"     • {entry['name']} ({entry['id']}) at {entry['time']}")

    print_footer()
    wait_for_enter()


def show_registered_students():
    """List all registered students"""
    print_header("👥  REGISTERED STUDENTS")

    db = StudentDatabase()
    students = db.get_all_students()

    if not students:
        print("\n  ⚠️  No students registered yet.")
        print("     Use 'Register Student' to add students from images.\n")
    else:
        print(f"\n  📊  Total Students: {len(students)}\n")
        print("  " + "-" * 66)
        
        for i, (sid, data) in enumerate(sorted(students.items()), 1):
            name = data.get('student_name', 'Unknown')
            count = data.get('recognition_count', 0)
            last = data.get('last_recognition_date', 'Never')
            
            if last != 'Never':
                try:
                    last = datetime.fromisoformat(last.replace('Z', '+00:00')).strftime("%b %d, %Y")
                except:
                    pass
            
            print(f"  {i:2}. 👤  {name}")
            print(f"       ID: {sid}  |  Recognitions: {count}  |  Last Seen: {last}")
            print()

    print_footer()
    wait_for_enter()


def register_student():
    """Launch bulk image registration"""
    print_header("📝  REGISTER STUDENT (FROM IMAGES)")
    
    print("\n  This will process all student folders in 'registration_images/'")
    print("  Each folder should be named with Student ID and contain face photos.\n")

    confirm = input("  ▶  Continue with registration? (y/N): ").strip().lower()
    if confirm != 'y':
        print("\n  ❌  Registration cancelled.")
        wait_for_enter()
        return

    print()
    register_from_images()


def attendance_menu():
    """Attendance mode selection"""
    while True:
        print_header("✅  MARK ATTENDANCE")

        print("  Choose attendance method:\n")
        print("  " + "-" * 50)
        print("  1. 📝  Manual Entry (One by One)")
        print("         • Type student IDs manually")
        print("         • Best for small groups")
        print()
        print("  2. ⚡  Quick Batch Mode")
        print("         • Enter multiple IDs (comma-separated)")
        print("         • Fast for large groups")
        print()
        print("  3. 📸  Face Recognition (From Images)")
        print("         • Scan images in 'faces_to_scan/' folder")
        print("         • Automatic matching and marking")
        print()
        print("  4. 📹  Live Camera Recognition")
        print("         • Open webcam for real-time tracking")
        print("         • Automatic marking on detection")
        print()
        print("  5. ⬅️  Back to Main Menu")
        print("  " + "-" * 50)

        choice = input("\n  ▶  Enter choice (1-5): ").strip()

        if choice == "1":
            run_simulated_attendance_mode()
        elif choice == "2":
            quick_attendance_for_multiple()
        elif choice == "3":
            recognize_faces_from_images()
            wait_for_enter()
        elif choice == "4":
            print("\n  🚀  Starting live recognition engine...")
            engine = OpenCVFaceEngine()
            engine.recognize_live()
            wait_for_enter()
        elif choice == "5":
            break
        else:
            print("\n  ❌  Invalid choice. Please enter 1-5.")
            wait_for_enter()


def export_menu():
    """Export and backup options"""
    print_header("💾  EXPORT & BACKUP")

    db = StudentDatabase()

    print("  Options:\n")
    print("  " + "-" * 50)
    print("  1. 📄  Export Students to CSV")
    print("  2. 💿  Create Database Backup")
    print("  3. 📂  Open Today's Attendance File Location")
    print("  4. ⬅️  Back to Main Menu")
    print("  " + "-" * 50)

    choice = input("\n  ▶  Enter choice (1-4): ").strip()

    if choice == "1":
        print("\n  ⏳  Exporting student list to CSV...")
        success = db.export_students_to_csv()
        if success:
            print("  ✅  Export successful!")
        else:
            print("  ❌  Export failed.")
            
    elif choice == "2":
        print("\n  ⏳  Creating database backup...")
        success = db.backup_database()
        if success:
            print("  ✅  Backup created!")
        else:
            print("  ❌  Backup failed.")
            
    elif choice == "3":
        print("\n  📁  TODAY'S ATTENDANCE FILE")
        print("  " + "-" * 50)
        try:
            filepath = get_current_attendance_file_path()
            print(f"  File: {filepath}")
            
            if os.path.exists(filepath):
                size = os.path.getsize(filepath)
                print(f"  Size: {size:,} bytes")
                print("  ✅  File exists")
            else:
                print("  ⚠️  File not created yet (no attendance this week)")

            if input("\n  ▶  Open folder in explorer? (y/N): ").strip().lower() == 'y':
                folder = os.path.dirname(filepath)
                if os.name == 'nt':
                    os.startfile(folder)
                elif sys.platform == 'darwin':
                    os.system(f'open "{folder}"')
                else:
                    os.system(f'xdg-open "{folder}"')
                print("  ✅  Folder opened.")
        except Exception as e:
            print(f"  ❌  Error: {e}")
        wait_for_enter()
        
    elif choice == "4":
        return
    else:
        print("\n  ❌  Invalid choice.")

    wait_for_enter()


def show_help():
    """Help and information"""
    print_header("❓  HELP & INFORMATION")

    print("\n  🎓  Attendance Tracking System v0.2")
    print("  " + "-" * 50)
    print("     • Register students using images in 'registration_images/ID/'")
    print("     • Mark attendance manually or via face recognition from images")
    print("     • Data stored in 'student_data/students.json'")
    print("     • Weekly Excel reports in 'attendance_files/'")
    print()
    print("  🚀  Next Version:")
    print("     • Live camera registration")
    print("     • Real-time face recognition")
    print("     • ESP32 hardware integration")

    print_footer()
    wait_for_enter()


def main_menu():
    """Main application loop"""
    while True:
        print_header()

        print("  MAIN MENU\n")
        print("  " + "-" * 50)
        print("  1. ✅  Mark Attendance")
        print("  2. 📝  Register Student (from images)")
        print("  3. 📊  View System Status")
        print("  4. 👥  View Registered Students")
        print("  5. 💾  Export & Backup")
        print("  6. 🖥️  Launch Premium GUI")
        print("  7. ❓  Help")
        print("  8. 🚪  Exit")
        print("  " + "-" * 50)

        choice = input("\n  ▶  Enter choice (1-8): ").strip()

        if choice == "1":
            attendance_menu()
        elif choice == "2":
            register_student()
        elif choice == "3":
            show_system_status()
        elif choice == "4":
            show_registered_students()
        elif choice == "5":
            export_menu()
        elif choice == "6":
            print("\n  🎨  Launching Premium Graphical Interface...")
            from gui_app import AttendanceGUI
            app = AttendanceGUI()
            app.mainloop()
        elif choice == "7":
            show_help()
        elif choice == "8":
            print_header("👋  GOODBYE!")
            print("\n  Thank you for using the Attendance Tracking System!")
            print("  Have a great day! 🌟\n")
            print_footer()
            break
        else:
            print("\n  ❌  Invalid choice. Please try again.")
            wait_for_enter()


def initialize_system():
    """System startup"""
    print_header("🚀  INITIALIZING SYSTEM")

    print("  ⏳  Starting up...\n")
    create_required_folders()

    print("  ✅  System ready!")
    print(f"     • Database: {Config.DATABASE_PATH}")
    print(f"     • Attendance Files: {Config.ATTENDANCE_FOLDER}")

    db = StudentDatabase()
    count = db.get_student_count()
    print(f"     • Registered Students: {count}")

    if count == 0:
        print("\n  💡  Tip: Use 'Register Student' to add students from images.")

    wait_for_enter()
    return True


def main():
    """Entry point"""
    try:
        if initialize_system():
            main_menu()
    except KeyboardInterrupt:
        print("\n\n  ⚠️  Interrupted by user. Goodbye! 👋\n")
    except Exception as e:
        print(f"\n  ❌  Fatal error: {e}")
        input("\n  ⏎  Press Enter to exit...")


if __name__ == "__main__":
    main()