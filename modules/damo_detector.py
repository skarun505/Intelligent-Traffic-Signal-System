"""
DAMO-YOLO Detector Module
=========================
Load and run inference with UVH-26 DAMO-YOLO model (.pth format)
"""

import cv2
import numpy as np
import torch
from typing import List, Tuple
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from modules.detector import Detection


class DAMOYOLODetector:
    """
    DAMO-YOLO detector for UVH-26 model.
    """
    
    VEHICLE_CLASS_IDS = list(range(14))  # All 14 UVH classes are vehicles
    
    def __init__(self, model_path: str = None):
        """Initialize DAMO-YOLO detector."""
        self.model_path = model_path if model_path else config.YOLO_MODEL
        self.model = None
        self.confidence_threshold = config.CONFIDENCE_THRESHOLD
        self.iou_threshold = config.IOU_THRESHOLD
        self.device = 'cpu'  # Use CPU by default
        
    def initialize(self) -> bool:
        """Load the DAMO-YOLO model."""
        try:
            print(f"📥 Loading DAMO-YOLO model: {self.model_path}")
            
            # Load the model checkpoint
            checkpoint = torch.load(self.model_path, map_location=self.device)
            
            # Try to extract model from checkpoint
            if isinstance(checkpoint, dict):
                if 'model' in checkpoint:
                    self.model = checkpoint['model']
                elif 'state_dict' in checkpoint:
                    # We need the model architecture, which we don't have
                    print("⚠️ Model requires architecture definition")
                    print("❌ DAMO-YOLO .pth model cannot be loaded directly")
                    print("💡 Try using ONNX export or original YOLO model instead")
                    return False
            else:
                self.model = checkpoint
            
            if self.model is None:
                return False
                
            self.model.eval()
            print("✅ DAMO-YOLO model loaded successfully!")
            return True
            
        except Exception as e:
            print(f"❌ Error loading DAMO-YOLO model: {e}")
            print("\n💡 DAMO-YOLO .pth files require specific architecture code.")
            print("   The UVH-26 repository should include model definition files.")
            return False
    
    def detect(self, frame: np.ndarray) -> List[Detection]:
        """Placeholder - DAMO-YOLO inference not implemented."""
        print("⚠️ DAMO-YOLO detection not fully implemented")
        return []


if __name__ == "__main__":
    detector = DAMOYOLODetector("UVH-26-MV-DAMO-YOLO-T.pth")
    if detector.initialize():
        print("✅ Model loaded!")
    else:
        print("❌ Failed to load model")
