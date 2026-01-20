"""
Configuration settings for the Intelligent Traffic Signal System
"""

# ============================================
# CAMERA SETTINGS
# ============================================
CAMERA_INDEX = 0  # Default webcam (change if using external camera)
FRAME_WIDTH = 640  # Balanced resolution for detection and performance
FRAME_HEIGHT = 480  # Balanced resolution
FPS = 30

# Performance optimization - BALANCED
PROCESS_EVERY_N_FRAMES = 2  # Process every 2nd frame (good balance)
JPEG_QUALITY = 75  # Reasonable quality

# ============================================
# YOLO MODEL SETTINGS
# ============================================
YOLO_MODEL = "UVH-26-MV-YOLOv11-S.pt"  # UVH-26 Custom trained model
CONFIDENCE_THRESHOLD = 0.1  # Very low for maximum detection
IOU_THRESHOLD = 0.3  # Low for better overlapping detection

# Class-specific confidence thresholds (UVH-26 class IDs)
CLASS_SPECIFIC_CONFIDENCE = {
    4: 0.1,    # Bus
    5: 0.1,    # Truck
    6: 0.05,   # Three-wheeler (Auto-rickshaw) - ABSOLUTE MINIMUM!
    7: 0.1,    # Two-wheeler
    9: 0.1,    # Mini-bus
}

# Auto-rickshaw aggressive detection
AUTO_AGGRESSIVE_MODE = True  # Enable super aggressive auto detection

# Performance settings - OPTIMIZED
YOLO_IMG_SIZE = 640  # Standard size
YOLO_HALF_PRECISION = False  # Set True if GPU available

# ============================================
# VEHICLE CLASSES MAPPING
# COCO classes to our 14 required classes
# ============================================
VEHICLE_CLASSES = {
    0: "Bicycle",
    1: "Motorcycle",
    2: "Scooter",
    3: "Auto-rickshaw",
    4: "Car",
    5: "Van",
    6: "Mini-Truck",
    7: "Bus",
    8: "Truck",
    9: "Tractor",
    10: "Ambulance",
    11: "Fire Truck",
    12: "Police Vehicle",
    13: "Others"
}

# COCO to Custom Class Mapping
# COCO classes: bicycle(1), car(2), motorcycle(3), bus(5), truck(7)
COCO_TO_CUSTOM = {
    1: 0,   # bicycle -> Bicycle
    3: 1,   # motorcycle -> Motorcycle
    2: 4,   # car -> Car
    5: 7,   # bus -> Bus
    7: 8,   # truck -> Truck
}

# ============================================
# VEHICLE WEIGHTS FOR TRAFFIC SCORE
# ============================================
VEHICLE_WEIGHTS = {
    "Bicycle": 0.3,
    "Motorcycle": 0.5,
    "Scooter": 0.5,
    "Auto-rickshaw": 1.5,
    "Car": 1.0,
    "Van": 2.0,
    "Mini-Truck": 2.5,
    "Bus": 3.0,
    "Truck": 3.0,
    "Tractor": 2.5,
    "Ambulance": 1.0,
    "Fire Truck": 3.0,
    "Police Vehicle": 1.0,
    "Others": 1.0
}

# ============================================
# TRAFFIC DENSITY THRESHOLDS
# ============================================
DENSITY_LOW_THRESHOLD = 10
DENSITY_HIGH_THRESHOLD = 25

DENSITY_LEVELS = {
    "LOW": {"min": 0, "max": 10, "color": "#00FF00"},
    "MEDIUM": {"min": 10, "max": 25, "color": "#FFD700"},
    "HIGH": {"min": 25, "max": float('inf'), "color": "#FF4444"}
}

# ============================================
# SIGNAL TIMING (in seconds)
# ============================================
SIGNAL_TIMING = {
    "LOW": 20,      # Green for 20 seconds
    "MEDIUM": 40,   # Green for 40 seconds
    "HIGH": 60      # Green for 60 seconds
}

YELLOW_DURATION = 3  # Yellow signal duration

# Signal Colors (RGB)
SIGNAL_COLORS = {
    "RED": (0, 0, 255),
    "YELLOW": (0, 255, 255),
    "GREEN": (0, 255, 0)
}

# ============================================
# COUNTING LINE SETTINGS
# ============================================
COUNTING_LINE_POSITION = 0.6  # Position as fraction of frame height
COUNTING_LINE_COLOR = (255, 0, 255)  # Magenta
COUNTING_LINE_THICKNESS = 3

# ============================================
# UI SETTINGS
# ============================================
BOUNDING_BOX_COLORS = {
    "Bicycle": (255, 200, 100),
    "Motorcycle": (100, 255, 200),
    "Scooter": (200, 100, 255),
    "Auto-rickshaw": (255, 255, 100),
    "Car": (100, 200, 255),
    "Van": (255, 100, 200),
    "Mini-Truck": (200, 255, 100),
    "Bus": (100, 100, 255),
    "Truck": (255, 100, 100),
    "Tractor": (100, 255, 100),
    "Ambulance": (255, 50, 50),
    "Fire Truck": (50, 50, 255),
    "Police Vehicle": (50, 150, 255),
    "Others": (200, 200, 200)
}

FONT_SCALE = 0.6
FONT_THICKNESS = 2

# ============================================
# FLASK SERVER SETTINGS
# ============================================
HOST = "0.0.0.0"
PORT = 5000
DEBUG = True

# Video Upload Settings
UPLOAD_FOLDER = "uploads"
ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'webm'}
MAX_VIDEO_SIZE = 500 * 1024 * 1024  # 500MB
