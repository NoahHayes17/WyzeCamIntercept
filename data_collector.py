import cv2
import os
import time

def main():
    # Use the new bridged IP of the Colima VM for the continuous RTSP stream
    rtsp_url = "rtsp://192.168.0.156:8554/cam"
    
    dataset_dir = "dataset"
    os.makedirs(dataset_dir, exist_ok=True)
    
    print(f"Attempting to connect to continuous bridged stream: {rtsp_url}")
    
    # Initialize VideoCapture for the smooth RTSP stream
    cap = cv2.VideoCapture(rtsp_url)
    
    if not cap.isOpened():
        print("Error: Could not open the RTSP stream. The bridge might still be connecting.")
        return

    print("Successfully connected to the smooth RTSP stream! Press 'q' to quit, 's' to save a frame.")
    
    saved_count = 0

    while True:
        ret, frame = cap.read()
        
        if not ret:
            print("Failed to grab frame. Stream might have disconnected.")
            time.sleep(1)
            cap = cv2.VideoCapture(rtsp_url)
            continue
            
        cv2.imshow("Wyze Cam Smooth Stream", frame)
        
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q'):
            print("Quitting data collection.")
            break
        elif key == ord('s'):
            filename = os.path.join(dataset_dir, f"frame_{saved_count:04d}.jpg")
            cv2.imwrite(filename, frame)
            print(f"Saved {filename}")
            saved_count += 1

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
