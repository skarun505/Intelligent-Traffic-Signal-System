"""
Intelligent Traffic Signal System - Main Application (Enhanced)
================================================================
Flask-based web server with:
- Live camera feed
- Video file upload
- Real-time dashboard
"""

import cv2
import time
import json
import threading
import os
from flask import Flask, Response, render_template, jsonify, request, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import numpy as np

import config
from modules.video_capture import VideoCapture
from modules.detector import VehicleDetector
from modules.classifier import VehicleClassifier
from modules.counter import VehicleCounter
from modules.density import TrafficDensityAnalyzer
from modules.signal_controller import SignalController


app = Flask(__name__)
CORS(app)
app.config['UPLOAD_FOLDER'] = config.UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = config.MAX_VIDEO_SIZE

# Create upload folder
os.makedirs(config.UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in config.ALLOWED_VIDEO_EXTENSIONS


# Global state
class TrafficSystem:
    def __init__(self):
        self.video = None
        self.detector = None
        self.classifier = None
        self.counter = None
        self.density_analyzer = None
        self.signal_controller = None
        
        self.is_running = False
        self.current_frame = None
        self.frame_lock = threading.Lock()
        
        # Video source control
        self.video_mode = "camera"  # "camera" or "file"
        self.video_path = None
        self.video_capture = None
        
        self.stats = {
            "total_vehicles": 0,
            "class_counts": {},
            "lane_counts": {},
            "traffic_score": 0,
            "density": "LOW",
            "signal_state": "RED",
            "time_remaining": 0,
            "fps": 0,
            "video_mode": "camera"
        }
        
    def initialize(self, mode="camera", video_path=None):
        """Initialize system with specified video source."""
        print(f"🚦 Initializing Traffic Signal System (Mode: {mode})...")
        
        self.video_mode = mode
        self.video_path = video_path
        
        if mode == "camera":
            self.video = VideoCapture()
            if not self.video.initialize():
                print("❌ Failed to initialize camera")
                return False
            width, height = self.video.get_frame_dimensions()
        else:
            # Video file mode
            if not video_path or not os.path.exists(video_path):
                print(f"❌ Video file not found: {video_path}")
                return False
            
            self.video_capture = cv2.VideoCapture(video_path)
            if not self.video_capture.isOpened():
                print("❌ Failed to open video file")
                return False
            
            width = int(self.video_capture.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(self.video_capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
            print(f"📹 Video loaded: {width}x{height}")
            
        self.detector = VehicleDetector()
        if not self.detector.initialize():
            print("❌ Failed to initialize detector")
            return False
        
        self.classifier = VehicleClassifier()
        self.counter = VehicleCounter(width, height)
        self.density_analyzer = TrafficDensityAnalyzer()
        self.signal_controller = SignalController()
        
        self.is_running = True
        self.stats["video_mode"] = mode
        print("✅ System initialized successfully!")
        return True
    
    def read_frame(self):
        """Read frame from current video source."""
        if self.video_mode == "camera" and self.video:
            return self.video.read_frame()
        elif self.video_mode == "file" and self.video_capture:
            ret, frame = self.video_capture.read()
            if not ret:
                # Loop video
                self.video_capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, frame = self.video_capture.read()
            return ret, frame
        return False, None
    
    def process_frame(self, frame):
        """Process a single frame."""
        start_time = time.time()
        
        # Detect vehicles
        detections = self.detector.detect(frame)
        
        # Classify vehicles
        detections = self.classifier.classify(detections, frame)
        
        # Count vehicles
        count_data = self.counter.count(detections)
        
        # Analyze density
        density_data = self.density_analyzer.analyze(count_data["class_counts"])
        
        # Update signal
        self.signal_controller.update_density(density_data["density"])
        signal_data = self.signal_controller.update()
        
        # Draw on frame
        output = self.classifier.draw_classifications(frame, detections)
        output = self.counter.draw_counting_info(output)
        output = self._draw_signal_status(output, signal_data, density_data)
        
        # Update stats
        fps = 1.0 / max(time.time() - start_time, 0.001)
        self.stats.update({
            "total_vehicles": count_data["total_count"],
            "class_counts": count_data["class_counts"],
            "lane_counts": count_data["lane_counts"],
            "traffic_score": density_data["score"],
            "density": density_data["density"],
            "signal_state": signal_data["state"],
            "time_remaining": signal_data["time_remaining"],
            "green_duration": signal_data["green_duration"],
            "fps": round(fps, 1)
        })
        
        return output
    
    def _draw_signal_status(self, frame, signal_data, density_data):
        """Draw signal status on frame."""
        h, w = frame.shape[:2]
        
        # Signal light
        signal_x, signal_y = w - 100, 50
        colors = {"RED": (0, 0, 255), "YELLOW": (0, 255, 255), "GREEN": (0, 255, 0)}
        
        # Draw signal box
        cv2.rectangle(frame, (signal_x - 30, signal_y - 40), (signal_x + 30, signal_y + 100), (50, 50, 50), -1)
        cv2.rectangle(frame, (signal_x - 30, signal_y - 40), (signal_x + 30, signal_y + 100), (100, 100, 100), 2)
        
        # Draw lights
        positions = [(signal_x, signal_y), (signal_x, signal_y + 40), (signal_x, signal_y + 80)]
        states = ["RED", "YELLOW", "GREEN"]
        
        for pos, state in zip(positions, states):
            color = colors[state] if signal_data["state"] == state else (30, 30, 30)
            cv2.circle(frame, pos, 18, color, -1)
            cv2.circle(frame, pos, 18, (100, 100, 100), 2)
        
        # Timer
        cv2.putText(frame, f"{signal_data['time_remaining']:.0f}s", (signal_x - 20, signal_y + 130),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Density indicator
        density_color = {"LOW": (0, 255, 0), "MEDIUM": (0, 215, 255), "HIGH": (0, 0, 255)}
        cv2.rectangle(frame, (w - 180, 10), (w - 120, 40), density_color.get(density_data["density"], (255,255,255)), -1)
        cv2.putText(frame, density_data["density"], (w - 175, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2)
        
        # Score
        cv2.putText(frame, f"Score: {density_data['score']}", (w - 180, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Mode indicator
        mode_text = "LIVE CAMERA" if self.video_mode == "camera" else "VIDEO FILE"
        cv2.putText(frame, mode_text, (10, h - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        
        return frame
    
    def stop(self):
        """Stop the system."""
        self.is_running = False
        if self.video:
            self.video.stop()
        if self.video_capture:
            self.video_capture.release()
    
    def switch_mode(self, mode, video_path=None):
        """Switch between camera and video file mode."""
        self.stop()
        time.sleep(0.5)
        self.counter.reset_counts()
        return self.initialize(mode, video_path)


system = TrafficSystem()


def generate_frames():
    """Generate video frames with frame skipping for better performance."""
    frame_count = 0
    last_processed_frame = None
    
    while system.is_running:
        ret, frame = system.read_frame()
        if not ret:
            continue
        
        frame_count += 1
        
        # Process every Nth frame for detection
        if frame_count % config.PROCESS_EVERY_N_FRAMES == 0:
            output = system.process_frame(frame)
            last_processed_frame = output
        elif last_processed_frame is not None:
            # Use last processed frame with updated overlays
            output = last_processed_frame
        else:
            # First frame
            output = system.process_frame(frame)
            last_processed_frame = output
            
        with system.frame_lock:
            system.current_frame = output
        
        # Optimized JPEG encoding
        _, buffer = cv2.imencode('.jpg', output, 
                                  [cv2.IMWRITE_JPEG_QUALITY, config.JPEG_QUALITY,
                                   cv2.IMWRITE_JPEG_OPTIMIZE, 1])
        yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')


@app.route('/')
def index():
    """Render main dashboard."""
    return render_template('index.html')


@app.route('/video_feed')
def video_feed():
    """Video streaming route."""
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/api/stats')
def get_stats():
    """Get current statistics."""
    return jsonify(system.stats)


@app.route('/api/reset')
def reset_counts():
    """Reset vehicle counts."""
    system.counter.reset_counts()
    system.signal_controller.reset()
    return jsonify({"status": "reset", "message": "Counts reset successfully"})


@app.route('/api/status')
def get_status():
    """Get system status."""
    return jsonify({
        "running": system.is_running,
        "mode": system.video_mode,
        "video_path": system.video_path
    })


@app.route('/api/upload_video', methods=['POST'])
def upload_video():
    """Handle video file upload."""
    if 'video' not in request.files:
        return jsonify({"error": "No video file provided"}), 400
    
    file = request.files['video']
    
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Switch to video file mode
        success = system.switch_mode("file", filepath)
        
        if success:
            return jsonify({
                "status": "success",
                "message": "Video uploaded and loaded successfully",
                "filename": filename
            })
        else:
            return jsonify({"error": "Failed to load video"}), 500
    
    return jsonify({"error": "Invalid file type"}), 400


@app.route('/api/switch_to_camera', methods=['POST'])
def switch_to_camera():
    """Switch back to live camera."""
    success = system.switch_mode("camera")
    
    if success:
        return jsonify({
            "status": "success",
            "message": "Switched to live camera"
        })
    else:
        return jsonify({"error": "Failed to initialize camera"}), 500


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serve uploaded files."""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚦 INTELLIGENT TRAFFIC SIGNAL SYSTEM (Enhanced)")
    print("="*60 + "\n")
    
    if system.initialize():
        print(f"\n🌐 Starting server at http://localhost:{config.PORT}")
        print("📺 Open browser to view the dashboard")
        print("\n✨ New Features:")
        print("  - Live camera detection")
        print("  - Video file upload support")
        print("  - Enhanced two-wheeler detection")
        print("\n")
        app.run(host=config.HOST, port=config.PORT, debug=False, threaded=True)
    else:
        print("❌ Failed to start system")
