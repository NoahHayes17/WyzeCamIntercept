import cv2
import os
import time
import threading

class CameraStream:
    def __init__(self, name, rtsp_url):
        self.name = name
        self.rtsp_url = rtsp_url
        self.cap = cv2.VideoCapture(rtsp_url)
        self.latest_frame = None
        self.is_running = True
        
        # We start a background thread for each camera.
        # This is CRITICAL for multiple RTSP streams, otherwise
        # OpenCV's buffer fills up and causes massive lag.
        self.thread = threading.Thread(target=self._update, daemon=True)
        self.thread.start()

    def _update(self):
        while self.is_running:
            if not self.cap.isOpened():
                print(f"[{self.name}] Stream disconnected. Reconnecting...")
                time.sleep(2)
                self.cap = cv2.VideoCapture(self.rtsp_url)
                continue

            ret, frame = self.cap.read()
            if ret:
                # Constantly keep only the most recent frame
                self.latest_frame = frame
            else:
                time.sleep(0.1)

    def get_latest_frame(self):
        return self.latest_frame

    def stop(self):
        self.is_running = False
        self.cap.release()

def main():
    # You will update these URLs on Monday to match the 5 cameras
    # Currently pointing to the single camera we know works for testing
    wb_ip = "192.168.0.156"
    
    cameras = [
        {"name": "cam1", "url": f"rtsp://{wb_ip}:8554/cam"},
        # Example of how you will add the other cameras:
        # {"name": "cam2", "url": f"rtsp://{wb_ip}:8554/cam2"},
        # {"name": "cam3", "url": f"rtsp://{wb_ip}:8554/cam3"},
    ]
    
    # How often to save a frame to the Synology drive (in seconds)
    SNAPSHOT_INTERVAL = 1.0  
    
    dataset_dir = "dataset_multicam"
    os.makedirs(dataset_dir, exist_ok=True)
    
    print(f"Starting Multi-Camera Data Collector. Saving 1 frame every {SNAPSHOT_INTERVAL} seconds...")
    print("Press Ctrl+C to stop.")
    
    # Initialize all camera streams
    active_streams = []
    for cam in cameras:
        print(f"Connecting to {cam['name']} at {cam['url']}...")
        stream = CameraStream(cam["name"], cam["url"])
        active_streams.append(stream)
        
    saved_count = 0

    try:
        while True:
            # Wait for the next interval
            time.sleep(SNAPSHOT_INTERVAL)
            
            timestamp = int(time.time())
            
            for stream in active_streams:
                frame = stream.get_latest_frame()
                if frame is not None:
                    # Save the frame: dataset_multicam/cam1_1781210000.jpg
                    filename = os.path.join(dataset_dir, f"{stream.name}_{timestamp}.jpg")
                    cv2.imwrite(filename, frame)
                    print(f"Saved {filename}")
                    
            saved_count += 1

    except KeyboardInterrupt:
        print("\nStopping data collection...")
        
    finally:
        for stream in active_streams:
            stream.stop()
        print("All streams closed.")

if __name__ == "__main__":
    main()
