"""
MODULE 3: Vehicle Classification (UVH-26 Model)
================================================
Map UVH-26 model outputs to project requirements.

UVH-26 Model Classes (14 classes):
1. Hatchback, 2. Sedan, 3. SUV, 4. MUV, 5. Bus, 6. Truck,
7. Three-wheeler, 8. Two-wheeler, 9. LCV, 10. Mini-bus,
11. Tempo-traveller, 12. Bicycle, 13. Van, 14. Others

Project Requirements (14 classes):
Bicycle, Motorcycle, Scooter, Auto-rickshaw, Car, Van, Mini-Truck,
Bus, Truck, Tractor, Ambulance, Fire Truck, Police Vehicle, Others
"""

import cv2
import numpy as np
from typing import List
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from modules.detector import Detection


class VehicleClassifier:
    """
    Map UVH-26 model outputs to project requirement classes.
    """
    
    # UVH-26 class index to name (as per uvh_classes.txt)
    UVH_CLASSES = {
        0: 'Hatchback',
        1: 'Sedan',
        2: 'SUV',
        3: 'MUV',
        4: 'Bus',
        5: 'Truck',
        6: 'Three-wheeler',
        7: 'Two-wheeler',
        8: 'LCV',
        9: 'Mini-bus',
        10: 'Tempo-traveller',
        11: 'Bicycle',
        12: 'Van',
        13: 'Others'
    }
    
    # UVH-26 to Project mapping
    MAPPING = {
        'Hatchback': 'Car',
        'Sedan': 'Car',
        'SUV': 'Car',
        'MUV': 'Van',
        'Bus': 'Bus',
        'Truck': 'Truck',
        'Three-wheeler': 'Auto-rickshaw',
        'Two-wheeler': 'Motorcycle',  # Will refine
        'LCV': 'Mini-Truck',
        'Mini-bus': 'Bus',
        'Tempo-traveller': 'Van',
        'Bicycle': 'Bicycle',
        'Van': 'Van',
        'Others': 'Others'
    }
    
    def __init__(self):
        """Initialize the vehicle classifier."""
        print("✅ UVH-26 Vehicle Classifier initialized")
    
    def classify(self, detections: List[Detection], frame: np.ndarray = None) -> List[Detection]:
        """
        Map UVH-26 classes to project requirements.
        """
        classified = []
        
        for det in detections:
            # Get UVH class name (model outputs class_id 0-13)
            uvh_name = self.UVH_CLASSES.get(det.class_id, det.class_name)
            
            # Map to project class
            project_class = self._refine_class(det, uvh_name, frame)
            
            # Update detection
            det.class_name = project_class
            classified.append(det)
        
        return classified
    
    def _refine_class(self, det: Detection, uvh_class: str, frame=None) -> str:
        """Refine UVH class to project class with AGGRESSIVE auto-rickshaw detection."""
        # Get base mapping
        base_class = self.MAPPING.get(uvh_class, 'Others')
        
        # SUPER AGGRESSIVE: Auto-rickshaw detection
        if config.AUTO_AGGRESSIVE_MODE and frame is not None:
            # Strategy 1: Yellow color (most reliable for Indian autos)
            color = self._get_color(det, frame)
            if color == 'yellow':
                # ANY yellow vehicle is likely an auto-rickshaw
                return 'Auto-rickshaw'
            
            # Strategy 2: Size + aspect ratio (auto-rickshaws have specific dimensions)
            area = det.area
            aspect_ratio = det.width / max(det.height, 1)
            
            # Auto-rickshaws are typically:
            # - Medium size (not too small like bikes, not too big like cars)
            # - More square aspect ratio (1.0 - 1.6)
            if (5000 < area < 30000) and (0.8 < aspect_ratio < 1.8):
                # If it's in auto-rickshaw size range AND yellow-ish
                if color in ['yellow', 'unknown']:
                    # Likely auto-rickshaw
                    return 'Auto-rickshaw'
        
        # SPECIAL: Check for yellow vehicles in common misclassifications
        if frame is not None and base_class in ['Motorcycle', 'Scooter', 'Car']:
            color = self._get_color(det, frame)
            if color == 'yellow':
                # Yellow vehicles in India are typically auto-rickshaws
                return 'Auto-rickshaw'
        
        # Refine Two-wheeler (Motorcycle vs Scooter vs Auto-rickshaw)
        if base_class == 'Motorcycle':
            # Check for yellow (auto-rickshaw)
            if frame is not None:
                color = self._get_color(det, frame)
                if color == 'yellow':
                    return 'Auto-rickshaw'
            
            # Size-based classification
            if det.area < 7000:  # Smaller = Scooter
                return 'Scooter'
            return 'Motorcycle'
        
        # Refine Truck (check for Fire Truck or Tractor)
        if base_class == 'Truck':
            if frame is not None:
                color = self._get_color(det, frame)
                if color == 'red':
                    return 'Fire Truck'
            
            aspect_ratio = det.width / max(det.height, 1)
            if aspect_ratio > 2.3:  # Wide = Tractor
                return 'Tractor'
        
        # Refine Car (check for emergency vehicles or auto-rickshaw)
        if base_class == 'Car':
            if frame is not None:
                color = self._get_color(det, frame)
                if color == 'yellow':
                    # Small yellow car? Likely auto-rickshaw
                    if det.area < 25000:
                        return 'Auto-rickshaw'
                if color == 'white':
                    return 'Ambulance'
                if color == 'blue':
                    return 'Police Vehicle'
        
        return base_class
    
    def _get_color(self, det: Detection, frame: np.ndarray) -> str:
        """Get dominant color (red/white/blue/yellow/unknown) - AGGRESSIVE yellow detection."""
        try:
            roi = frame[det.y1:det.y2, det.x1:det.x2]
            if roi.size == 0:
                return 'unknown'
            
            hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
            
            # Color masks
            # Red (two ranges for wraparound)
            red1 = cv2.inRange(hsv, (0, 100, 100), (10, 255, 255))
            red2 = cv2.inRange(hsv, (160, 100, 100), (180, 255, 255))
            red_px = cv2.countNonZero(red1) + cv2.countNonZero(red2)
            
            # White
            white_px = cv2.countNonZero(cv2.inRange(hsv, (0, 0, 200), (180, 30, 255)))
            
            # Blue
            blue_px = cv2.countNonZero(cv2.inRange(hsv, (100, 100, 100), (130, 255, 255)))
            
            # Yellow (AGGRESSIVE - wider range for Indian auto-rickshaws)
            # Includes orange-yellow, bright yellow, greenish-yellow
            yellow1 = cv2.inRange(hsv, (15, 80, 80), (35, 255, 255))  # Wider hue range
            yellow2 = cv2.inRange(hsv, (20, 50, 100), (30, 255, 255))  # Lower saturation for faded yellow
            yellow_px = cv2.countNonZero(yellow1) + cv2.countNonZero(yellow2)
            
            total = roi.shape[0] * roi.shape[1]
            
            # Check percentages
            red_p = red_px / total
            white_p = white_px / total
            blue_p = blue_px / total
            yellow_p = yellow_px / total
            
            # Determine dominant color (PRIORITIZE YELLOW for autos!)
            if yellow_p > 0.15:  # LOWERED from 25% to 15%! More sensitive
                return 'yellow'
            if red_p > 0.3:
                return 'red'
            if white_p > 0.5:
                return 'white'
            if blue_p > 0.3:
                return 'blue'
            
            return 'unknown'
        except:
            return 'unknown'
    
    def draw_classifications(self, frame: np.ndarray, detections: List[Detection]) -> np.ndarray:
        """Draw bounding boxes with labels."""
        output = frame.copy()
        
        for det in detections:
            color = config.BOUNDING_BOX_COLORS.get(det.class_name, (0, 255, 0))
            
            # Draw box
            cv2.rectangle(output, (det.x1, det.y1), (det.x2, det.y2), color, 2)
            
            # Label
            label = f"{det.class_name}: {det.confidence:.2f}"
            (w, h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 
                                         config.FONT_SCALE, config.FONT_THICKNESS)
            
            # Background
            cv2.rectangle(output, (det.x1, det.y1 - h - 10), 
                         (det.x1 + w, det.y1), color, -1)
            
            # Text
            cv2.putText(output, label, (det.x1, det.y1 - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, config.FONT_SCALE,
                       (0, 0, 0), config.FONT_THICKNESS)
        
        return output


if __name__ == "__main__":
    print("UVH-26 Vehicle Classifier Test")
    classifier = VehicleClassifier()
    print("✅ Ready!")
