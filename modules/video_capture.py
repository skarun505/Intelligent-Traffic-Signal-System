"""
MODULE 1: Live Video Input
===========================
Captures live video using the laptop webcam.
Pre-recorded videos are strictly not allowed.
"""

import cv2
import numpy as np
from typing import Optional, Tuple, Generator
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


class VideoCapture:
    """
    Handles live video capture from webcam.
    
    Features:
    - Initialize camera using OpenCV
    - Read frames continuously
    - Send frames to detection module
    """
    
    def __init__(self, camera_index: int = None):
        """
        Initialize the video capture module.
        
        Args:
            camera_index: Index of the camera to use (default from config)
        """
        self.camera_index = camera_index if camera_index is not None else config.CAMERA_INDEX
        self.cap = None
        self.is_running = False
        self.frame_width = config.FRAME_WIDTH
        self.frame_height = config.FRAME_HEIGHT
        self.fps = config.FPS
        
    def initialize(self) -> bool:
        """
        Initialize the webcam capture.
        
        Returns:
            bool: True if camera initialized successfully, False otherwise
        """
        try:
            # Try DirectShow backend for Windows (faster)
            self.cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
            
            if not self.cap.isOpened():
                # Fallback to default backend
                self.cap = cv2.VideoCapture(self.camera_index)
                
            if not self.cap.isOpened():
                print(f"Error: Could not open camera at index {self.camera_index}")
                return False
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
            self.cap.set(cv2.CAP_PROP_FPS, self.fps)
            
            # Get actual properties (may differ from requested)
            actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            actual_fps = int(self.cap.get(cv2.CAP_PROP_FPS))
            
            print(f"✅ Camera initialized successfully!")
            print(f"   Resolution: {actual_width}x{actual_height}")
            print(f"   FPS: {actual_fps}")
            
            self.is_running = True
            return True
            
        except Exception as e:
            print(f"Error initializing camera: {e}")
            return False
    
    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Read a single frame from the camera.
        
        Returns:
            Tuple[bool, Optional[np.ndarray]]: (success, frame)
        """
        if self.cap is None or not self.cap.isOpened():
            return False, None
            
        ret, frame = self.cap.read()
        
        if not ret:
            return False, None
            
        return True, frame
    
    def get_frames(self) -> Generator[np.ndarray, None, None]:
        """
        Generator that yields frames continuously.
        
        Yields:
            np.ndarray: Video frame
        """
        while self.is_running:
            ret, frame = self.read_frame()
            if ret:
                yield frame
            else:
                break
    
    def get_frame_dimensions(self) -> Tuple[int, int]:
        """
        Get the dimensions of frames from the camera.
        
        Returns:
            Tuple[int, int]: (width, height)
        """
        if self.cap is not None and self.cap.isOpened():
            width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            return width, height
        return self.frame_width, self.frame_height
    
    def stop(self):
        """Stop the video capture."""
        self.is_running = False
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        print("📷 Camera stopped")
    
    def __del__(self):
        """Destructor to ensure camera is released."""
        self.stop()


# Test function
if __name__ == "__main__":
    print("Testing Video Capture Module...")
    
    video = VideoCapture()
    
    if video.initialize():
        print("\nPress 'q' to quit the test")
        
        for frame in video.get_frames():
            # Display the frame
            cv2.imshow("Live Camera Feed - Press 'q' to quit", frame)
            
            # Break on 'q' key
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        video.stop()
        cv2.destroyAllWindows()
    else:
        print("Failed to initialize camera!")
