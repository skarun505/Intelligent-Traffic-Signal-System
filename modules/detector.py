"""
MODULE 2: Vehicle Detection
============================
Detect vehicles using a pre-trained object detection model (YOLOv8).
"""

import cv2
import numpy as np
from typing import List, Tuple, Dict, Any
from ultralytics import YOLO
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


class Detection:
    """Represents a single vehicle detection."""
    
    def __init__(self, bbox: Tuple[int, int, int, int], confidence: float, 
                 class_id: int, class_name: str):
        """
        Initialize a detection.
        
        Args:
            bbox: (x1, y1, x2, y2) bounding box coordinates
            confidence: Detection confidence score (0-1)
            class_id: Class ID from the model
            class_name: Human-readable class name
        """
        self.bbox = bbox
        self.x1, self.y1, self.x2, self.y2 = bbox
        self.confidence = confidence
        self.class_id = class_id
        self.class_name = class_name
        self.center = ((self.x1 + self.x2) // 2, (self.y1 + self.y2) // 2)
        self.width = self.x2 - self.x1
        self.height = self.y2 - self.y1
        self.area = self.width * self.height
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert detection to dictionary."""
        return {
            "bbox": self.bbox,
            "confidence": round(self.confidence, 2),
            "class_id": self.class_id,
            "class_name": self.class_name,
            "center": self.center,
            "area": self.area
        }


class VehicleDetector:
    """
    Vehicle detection using YOLOv8.
    
    Features:
    - Load YOLO model
    - Run inference on each frame
    - Extract bounding boxes and confidence scores
    """
    
    # COCO vehicle class IDs
    VEHICLE_COCO_IDS = [1, 2, 3, 5, 7]  # bicycle, car, motorcycle, bus, truck
    
    def __init__(self, model_path: str = None):
        """
        Initialize the vehicle detector.
        
        Args:
            model_path: Path to YOLO model (default from config)
        """
        self.model_path = model_path if model_path else config.YOLO_MODEL
        self.model = None
        self.confidence_threshold = config.CONFIDENCE_THRESHOLD
        self.iou_threshold = config.IOU_THRESHOLD
        
    def initialize(self) -> bool:
        """
        Load the YOLO model.
        
        Returns:
            bool: True if model loaded successfully
        """
        try:
            print(f"📥 Loading YOLO model: {self.model_path}")
            self.model = YOLO(self.model_path)
            print("✅ YOLO model loaded successfully!")
            return True
        except Exception as e:
            print(f"❌ Error loading YOLO model: {e}")
            return False
    
    def detect(self, frame: np.ndarray) -> List[Detection]:
        """
        Detect vehicles with class-specific confidence thresholds.
        
        Args:
            frame: Input image frame (BGR format)
            
        Returns:
            List[Detection]: List of detected vehicles
        """
        if self.model is None:
            print("Error: Model not initialized!")
            return []
        
        detections = []
        
        try:
            # Run YOLO inference with base confidence (lower to catch more)
            results = self.model(
                frame, 
                conf=0.1,  # Very low to get all detections, we'll filter manually
                iou=self.iou_threshold,
                imgsz=config.YOLO_IMG_SIZE,
                verbose=False
            )
            
            # Process results with class-specific filtering
            for result in results:
                boxes = result.boxes
                
                if boxes is None:
                    continue
                    
                for box in boxes:
                    # Get class ID
                    class_id = int(box.cls[0])
                    
                    # Filter only vehicle classes
                    if class_id not in self.VEHICLE_COCO_IDS:
                        continue
                    
                    # Get confidence
                    confidence = float(box.conf[0])
                    
                    # Apply class-specific confidence thresholds
                    threshold = config.CLASS_SPECIFIC_CONFIDENCE.get(
                        class_id, 
                        config.CONFIDENCE_THRESHOLD
                    )
                    
                    # Filter by threshold
                    if confidence < threshold:
                        continue
                    
                    # Get bounding box coordinates
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    
                    # Get class name from model
                    coco_name = self.model.names[class_id]
                    
                    # Create detection object
                    detection = Detection(
                        bbox=(x1, y1, x2, y2),
                        confidence=confidence,
                        class_id=class_id,
                        class_name=coco_name
                    )
                    
                    detections.append(detection)
                    
        except Exception as e:
            print(f"Error during detection: {e}")
            
        return detections
    
    def draw_detections(self, frame: np.ndarray, detections: List[Detection]) -> np.ndarray:
        """
        Draw bounding boxes on the frame.
        
        Args:
            frame: Input image frame
            detections: List of detections to draw
            
        Returns:
            np.ndarray: Frame with drawn bounding boxes
        """
        output_frame = frame.copy()
        
        for det in detections:
            # Get color based on class
            color = config.BOUNDING_BOX_COLORS.get(det.class_name, (0, 255, 0))
            
            # Draw bounding box
            cv2.rectangle(
                output_frame,
                (det.x1, det.y1),
                (det.x2, det.y2),
                color,
                2
            )
            
            # Prepare label
            label = f"{det.class_name}: {det.confidence:.2f}"
            
            # Get label size
            (label_width, label_height), baseline = cv2.getTextSize(
                label,
                cv2.FONT_HERSHEY_SIMPLEX,
                config.FONT_SCALE,
                config.FONT_THICKNESS
            )
            
            # Draw label background
            cv2.rectangle(
                output_frame,
                (det.x1, det.y1 - label_height - 10),
                (det.x1 + label_width, det.y1),
                color,
                -1
            )
            
            # Draw label text
            cv2.putText(
                output_frame,
                label,
                (det.x1, det.y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                config.FONT_SCALE,
                (0, 0, 0),
                config.FONT_THICKNESS
            )
            
        return output_frame
    
    def get_detection_count(self, detections: List[Detection]) -> int:
        """Get the total number of detections."""
        return len(detections)


# Test function
if __name__ == "__main__":
    print("Testing Vehicle Detector Module...")
    
    from video_capture import VideoCapture
    
    # Initialize modules
    video = VideoCapture()
    detector = VehicleDetector()
    
    if video.initialize() and detector.initialize():
        print("\nPress 'q' to quit the test")
        
        for frame in video.get_frames():
            # Detect vehicles
            detections = detector.detect(frame)
            
            # Draw detections
            output_frame = detector.draw_detections(frame, detections)
            
            # Display count
            cv2.putText(
                output_frame,
                f"Vehicles: {len(detections)}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )
            
            # Show frame
            cv2.imshow("Vehicle Detection Test - Press 'q' to quit", output_frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        video.stop()
        cv2.destroyAllWindows()
