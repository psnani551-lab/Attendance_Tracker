"""
Attendance Module (Simulated Mode)
For Version 0 - Manual student ID input without camera
Based strictly on Claude's pseudocode
"""
import re
import time
from datetime import datetime
from database import StudentDatabase
from excel_handler import add_attendance_entry, get_today_attendance_count, get_today_attendance_list
from config import Config, Messages


def validate_student_id_format(student_id: str) -> bool:
    """
    Validate student ID format using regex pattern from config
    
    Args:
        student_id: string input from user
    
    Returns:
        Boolean: True if valid format, False otherwise
    """
    if not student_id or not isinstance(student_id, str):
        return False
    
    student_id = student_id.strip().upper()
    pattern = Config.STUDENT_ID_PATTERN
    
    return bool(re.match(pattern, student_id))


def simulate_attendance_single_student() -> bool:
    """
    Simulate attendance for one student using manual ID input
    Follows exact pseudocode flow:
    1. Take Student ID as input
    2. Validate format
    3. Check student database
    4. Call excel_handler
    5. Print feedback
    
    Returns:
        Boolean: True if attendance marked, False if failed or cancelled
    """
    print("\n" + "="*60)
    print(" " * 15 + "ATTENDANCE MARKING (SIMULATED MODE)")
    print("=" * 60)
    
    # Step 1: Take Student ID as input
    print(f"\nEnter Student ID (e.g., {Config.STUDENT_ID_EXAMPLE})")
    print("Type 'cancel' to return to menu")
    student_id = input(" > ").strip().upper()  # Uppercase early
    
    # Check for exit command
    if student_id.lower() in ['cancel', 'exit', 'quit', 'q', '0']:
        print("\nReturning to main menu...")
        return False
    
    # Step 2: Validate using Config.STUDENT_ID_PATTERN
    if not validate_student_id_format(student_id):
        print(f"\n✗ {Messages.REG_INVALID_ID.format(Config.STUDENT_ID_EXAMPLE)}")
        print(f"You entered: '{student_id}'")
        print(f"Expected format: {Config.STUDENT_ID_EXAMPLE}")
        return False
    
    # Step 3: Check student database
    db = StudentDatabase()
    
    if not db.student_exists(student_id):
        print(f"\n✗ Student '{student_id}' not found in database!")
        print("Please register the student first.")
        return False
    
    # Get student details
    student = db.get_student(student_id)
    if not student:
        print(f"\n✗ Error retrieving student '{student_id}' details")
        return False
    
    student_name = student['student_name']
    print(f"\n✓ Student found: {student_name}")
    print(f"ID: {student_id}")
    
    # Confirm attendance
    print(f"\nMark attendance for {student_name}?")
    confirm = input("Enter 'Y' to confirm, any other key to cancel: ").strip().upper()
    
    if confirm != 'Y':
        print("Attendance marking cancelled.")
        return False
    
    # Step 4: Call excel_handler
    print(f"\nMarking attendance for {student_name}...")
    success, message = add_attendance_entry(student_id, student_name)
    
    # Step 5: Print feedback
    if success:
        print(f"\n✅ {Messages.ATT_MARKED.format(student_name)}")
        print(f"{message}")
        
        # Update recognition stats in database
        db.update_recognition_stats(student_id)
        
        # Show full timestamp (date + time, per pseudocode)
        now = datetime.now()
        current_date = now.strftime(Config.DATE_FORMAT)
        current_time = now.strftime(Config.TIME_FORMAT)
        print(f"📅 Date: {current_date}")
        print(f"🕒 Time: {current_time}")
        
        return True
    else:
        print(f"\n❌ Attendance failed!")
        print(f"Reason: {message}")
        return False


def run_simulated_attendance_mode() -> None:
    """
    Main simulated attendance loop
    Continuous loop until user chooses to exit
    """
    print("\n" + "="*60)
    print(" " * 10 + "SIMULATED ATTENDANCE SYSTEM v0.1")
    print("=" * 60)
    
    # Load database
    print(f"\n{Messages.ATT_LOADING}")
    db = StudentDatabase()
    student_count = db.get_student_count()
    
    if student_count == 0:
        print(f"\n{Messages.ATT_NO_STUDENTS}")
        print("Please register students first.")
        input("\nPress Enter to continue...")
        return
    
    print(f"{Messages.ATT_LOADED.format(student_count)}")
    
    # Show today's attendance count
    today_count = get_today_attendance_count()
    print(f"Today's attendance so far: {today_count} students")
    
    print("\n" + "-"*60)
    print("INSTRUCTIONS:")
    print("• Enter Student ID to mark attendance")
    print("• Type 'exit' to return to main menu")
    print("• Type 'list' to see registered students")
    print("• Type 'today' to see today's attendance")
    print("• Type 'help' for commands")
    print("• Type 'batch' for batch attendance mode")
    print("-"*60)
    
    # Main continuous loop
    attendance_marked = 0
    session_start = datetime.now()
    
    while True:
        print("\n" + "-"*40)
        
        # Show quick stats
        today_count = get_today_attendance_count()
        print(f"👥 Students registered: {student_count}")
        print(f"📊 Marked today: {today_count}")
        if student_count > 0:
            percentage = (today_count / student_count) * 100
            print(f"📈 Attendance rate: {percentage:.1f}%")
        print("-"*40)
        
        # Get user input
        print(f"\nEnter Student ID (e.g., {Config.STUDENT_ID_EXAMPLE}) or command:")
        user_input = input(" > ").strip()
        
        # Convert to lowercase for command matching
        user_input_lower = user_input.lower()
        
        # Check for exit command
        if user_input_lower in ['exit', 'quit', 'q', '0']:
            print("\nExiting simulated attendance mode...")
            break
        
        # Check for list command
        elif user_input_lower == 'list':
            print("\n📋 REGISTERED STUDENTS:")
            print("-"*50)
            students = db.get_all_students()
            
            if not students:
                print("No students registered.")
            else:
                for student_id, student_data in students.items():
                    name = student_data['student_name']
                    # Fixed: Use recognition_count instead of total_attendance
                    recognition_count = student_data.get('recognition_count', 0)
                    last_seen = student_data.get('last_recognition_date', 'Never')
                    
                    # Format last_seen if it's ISO string
                    if last_seen != 'Never' and '-' in last_seen:
                        try:
                            last_date = datetime.fromisoformat(last_seen)
                            last_seen = last_date.strftime(f"{Config.DATE_FORMAT} %H:%M")
                        except:
                            pass
                    
                    print(f"• {name} ({student_id})")
                    print(f"  Recognitions: {recognition_count}")
                    print(f"  Last seen: {last_seen}")
            
            input("\nPress Enter to continue...")
            continue
        
        # Check for today command
        elif user_input_lower == 'today':
            print("\n📅 TODAY'S ATTENDANCE:")
            print("-"*50)
            today_list = get_today_attendance_list()
            
            if not today_list:
                print("No attendance marked today yet.")
            else:
                for i, entry in enumerate(today_list, 1):
                    print(f"{i}. {entry['name']} ({entry['id']}) at {entry['time']}")
            
            input("\nPress Enter to continue...")
            continue
        
        # Check for help command
        elif user_input_lower == 'help':
            print("\n📖 AVAILABLE COMMANDS:")
            print("-"*50)
            print("exit/quit/q/0 - Return to main menu")
            print("list           - Show all registered students")
            print("today          - Show today's attendance")
            print("help           - Show this help message")
            print("batch          - Enter batch attendance mode")
            print("[Student ID]   - Mark attendance (e.g., 24054-EC-001)")
            input("\nPress Enter to continue...")
            continue
        
        # Check for batch command
        elif user_input_lower == 'batch':
            quick_attendance_for_multiple()
            continue
        
        # Process as Student ID
        student_id = user_input.upper()
        
        # Validate format
        if not validate_student_id_format(student_id):
            print(f"\n✗ {Messages.REG_INVALID_ID.format(Config.STUDENT_ID_EXAMPLE)}")
            print(f"You entered: '{user_input}'")
            print("Type 'help' for available commands")
            continue
        
        # Check if student exists
        if not db.student_exists(student_id):
            print(f"\n✗ Student '{student_id}' not found in database!")
            print("Type 'list' to see registered students")
            continue
        
        # Get student details
        student = db.get_student(student_id)
        student_name = student['student_name']
        
        # Show student info and confirm
        print(f"\n🎓 Student: {student_name}")
        print(f"🆔 ID: {student_id}")
        
        confirm = input("\nMark attendance? (Y/N): ").strip().upper()
        if confirm != 'Y':
            print("Skipped.")
            continue
        
        # Mark attendance
        print("Processing...")
        success, message = add_attendance_entry(student_id, student_name)
        
        # Print feedback
        if success:
            print(f"\n✅ {Messages.ATT_MARKED.format(student_name)}")
            print(f"{message}")
            
            # Update database stats
            db.update_recognition_stats(student_id)
            
            # Show full timestamp
            now = datetime.now()
            current_date = now.strftime(Config.DATE_FORMAT)
            current_time = now.strftime(Config.TIME_FORMAT)
            print(f"📅 Date: {current_date}")
            print(f"🕒 Time: {current_time}")
            
            attendance_marked += 1
            
            # Small delay for user to read feedback
            time.sleep(0.5)
        else:
            print(f"\n❌ Failed: {message}")
    
    # Session summary
    print("\n" + "="*60)
    print("SESSION SUMMARY")
    print("="*60)
    
    session_duration = datetime.now() - session_start
    minutes = session_duration.total_seconds() / 60
    
    print(f"Attendance marked this session: {attendance_marked}")
    print(f"Total marked today: {get_today_attendance_count()}")
    print(f"Session duration: {minutes:.1f} minutes")
    
    if attendance_marked > 0 and minutes > 0:
        rate = attendance_marked / minutes
        print(f"Marking rate: {rate:.1f} students/minute")
    
    print("\nReturning to main menu...")
    print("="*60)


def quick_attendance_for_multiple() -> None:
    """
    Quick attendance mode - enter multiple IDs separated by commas
    """
    print("\n" + "="*60)
    print(" " * 15 + "QUICK ATTENDANCE (BATCH MODE)")
    print("="*60)
    
    db = StudentDatabase()
    
    print("\nEnter multiple Student IDs separated by commas")
    print(f"Example: {Config.STUDENT_ID_EXAMPLE}, 24054-EC-002, 24054-EC-003")
    print("Type 'cancel' to return")
    
    user_input = input("\nEnter Student IDs: ").strip()
    
    if user_input.lower() in ['cancel', 'exit', 'quit']:
        print("Cancelled.")
        return
    
    # Split by commas
    student_ids = [sid.strip().upper() for sid in user_input.split(',')]
    student_ids = [sid for sid in student_ids if sid]  # Remove empty strings
    
    if not student_ids:
        print("No valid IDs entered.")
        return
    
    print(f"\nProcessing {len(student_ids)} student(s)...")
    print("-"*60)
    
    successful = 0
    failed = 0
    
    for student_id in student_ids:
        # Validate format
        if not validate_student_id_format(student_id):
            print(f"✗ {student_id} - Invalid format")
            failed += 1
            continue
        
        # Check if exists
        if not db.student_exists(student_id):
            print(f"✗ {student_id} - Not found in database")
            failed += 1
            continue
        
        # Get student name
        student = db.get_student(student_id)
        student_name = student['student_name']
        
        # Mark attendance
        success, message = add_attendance_entry(student_id, student_name)
        
        if success:
            print(f"✓ {student_name} ({student_id}) - Marked")
            db.update_recognition_stats(student_id)
            successful += 1
        else:
            print(f"✗ {student_name} ({student_id}) - {message}")
            failed += 1
    
    # Summary
    print("\n" + "="*60)
    print("BATCH PROCESSING COMPLETE")
    print("="*60)
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Total processed: {len(student_ids)}")
    print(f"Today's total attendance: {get_today_attendance_count()}")


# Test code
if __name__ == "__main__":
    print("🧪 Testing attendance.py (Simulated Mode)...")
    print("=" * 60)
    
    # Test 1: ID validation
    print("\n1. Testing ID validation...")
    test_ids = [
        "24054-EC-001",  # Valid
        "24054-ec-001",  # Valid (uppercases internally)
        "24054-EC-01",   # Invalid (only 2 digits at end)
        "ABCDE-EC-001",  # Invalid (letters instead of numbers at start)
        "24054-ECE-001",  # Invalid (3 letters in middle)
        "24054-EC-0012",  # Invalid (4 digits at end)
        "12345-AB-999",  # Valid
        "12345-AB-000",  # Valid (minimum)
        "99999-ZZ-999",  # Valid (maximum)
    ]
    
    for test_id in test_ids:
        is_valid = validate_student_id_format(test_id)
        print(f"  {test_id:15} : {'✓ Valid' if is_valid else '✗ Invalid'}")
    
    # Test 2: Database connectivity
    print("\n2. Testing database connectivity...")
    db = StudentDatabase()
    count = db.get_student_count()
    print(f"  Students in database: {count}")
    
    if count > 0:
        students = db.get_all_students()
        print("  Sample student IDs:")
        for i, student_id in enumerate(list(students.keys())[:3], 1):
            student = students[student_id]
            print(f"    {i}. {student['student_name']} ({student_id})")
    else:
        print("  No students in database. Need to register students first.")
    
    # Test 3: Excel handler integration
    print("\n3. Testing Excel handler...")
    try:
        today_count = get_today_attendance_count()
        print(f"  Today's attendance count: {today_count}")
    except Exception as e:
        print(f"  ⚠️  Excel handler not ready: {e}")
    
    print("\n" + "=" * 60)
    print("✅ attendance.py (Simulated Mode) ready for testing!")
    print("\nTo run the full simulated attendance system:")
    print("  from attendance import run_simulated_attendance_mode")
    print("  run_simulated_attendance_mode()")
    print("\nOr run from main.py once it's created.")