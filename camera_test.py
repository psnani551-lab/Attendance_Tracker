import cv2
import sys

def open_camera():
    print("🚀 Attempting to open camera...")
    # Initialize camera
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Error: Could not open camera.")
        return

    print("✅ Camera opened! Press 'q' to close the window.")
    
    while True:
        # Capture frame-by-frame
        ret, frame = cap.read()
        
        if not ret:
            print("❌ Error: Could not read frame.")
            break
            
        # Display the resulting frame
        cv2.imshow('Camera Preview - Attendance System', frame)
        
        # Break the loop on 'q' key press
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    # Release the capture and close windows
    cap.release()
    cv2.destroyAllWindows()
    print("👋 Camera closed.")

if __name__ == "__main__":
    try:
        open_camera()
    except Exception as e:
        print(f"❌ An error occurred: {e}")
