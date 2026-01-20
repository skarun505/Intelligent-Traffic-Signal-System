# 🚀 Quick Start Guide - Enhanced Traffic Signal System

## ✨ New Features

### 1. **Enhanced Two-Wheeler Detection**
   - Lower confidence threshold (0.25 → 0.2 for two-wheelers)
   - Dual-pass detection for motorcycles and bicycles
   - Improved classification accuracy

### 2. **Video Upload Support**
   - Upload local video files (.mp4, .avi, .mov, .mkv, .webm)
   - Switch between live camera and video file
   - Loop video playback

### 3. **Model Training (Optional)**
   - Fine-tune YOLOv8 on UVH-26 dataset
   - Custom training script included

---

## 🎯 How to Use

### **Option 1: Live Camera Detection (Default)**
1. Start the application:
   ```bash
   python app.py
   ```
2. Open browser: `http://localhost:5000`
3. Allow camera access when prompted
4. View real-time detection

### **Option 2: Upload Video File**
1. Start the application
2. Open browser: `http://localhost:5000`
3. Click **"📁 Upload Video"** button in Controls section
4. Select your video file (max 500MB)
5. Wait for upload and processing
6. View detection on uploaded video

### **Switch Between Modes**
- Click **"📷 Live Camera"** to use webcam
- Click **"📁 Upload Video"** to upload a file
- Counts reset automatically when switching

---

## 🎓 Training Custom Model (Advanced)

### Prerequisites
1. Download UVH-26 dataset from HuggingFace:
   ```
   https://huggingface.co/datasets/iisc-aim/UVH-26
   ```

2. Organize dataset:
   ```
   dataset/
   ├── images/
   │   ├── train/
   │   ├── val/
   │   └── test/
   └── labels/
       ├── train/
       ├── val/
       └── test/
   ```

### Start Training
```bash
python train_model.py
```

### Use Trained Model
1. After training completes, find model at:
   ```
   vehicle_detection/traffic_signal_model/weights/best.pt
   ```

2. Update `config.py`:
   ```python
   YOLO_MODEL = "vehicle_detection/traffic_signal_model/weights/best.pt"
   ```

3. Restart application

---

## 🔧 Configuration

### Adjust Detection Sensitivity
Edit `config.py`:

```python
# For more detections (may have false positives)
CONFIDENCE_THRESHOLD = 0.2
TWO_WHEELER_CONF_THRESHOLD = 0.15

# For fewer, more accurate detections
CONFIDENCE_THRESHOLD = 0.4
TWO_WHEELER_CONF_THRESHOLD = 0.3
```

### Change Signal Timing
```python
SIGNAL_TIMING = {
    "LOW": 15,      # seconds
    "MEDIUM": 30,   # seconds
    "HIGH": 45      # seconds
}
```

---

## 📊 Detection Improvements

### Two-Wheeler Detection Enhancements:

1. **Lower Confidence Threshold**
   - General vehicles: 25%
   - Two-wheelers: 20%

2. **Dual-Pass Detection**
   - First pass: Standard detection
   - Second pass: Focused on bicycles/motorcycles with 15% confidence

3. **Smart Classification**
   - Size-based differentiation
   - Aspect ratio analysis
   - Better scooter vs motorcycle classification

---

## 🐛 Troubleshooting

### Two-wheelers still not detected?
1. Ensure good lighting
2. Camera positioned for clear view
3. Try lowering `TWO_WHEELER_CONF_THRESHOLD` to 0.1
4. Use a better YOLO model: `yolov8s.pt` or `yolov8m.pt`

### Video upload not working?
1. Check file format (must be mp4, avi, mov, mkv, or webm)
2. Ensure file size < 500MB
3. Check uploads folder permissions

### Camera not starting?
1. Close other applications using camera
2. Check camera permissions
3. Try different camera index in `config.py`

---

## 📈 Performance Tips

1. **For faster processing:**
   - Use `yolov8n.pt` (fastest)
   - Lower resolution: `FRAME_WIDTH = 640`

2. **For better accuracy:**
   - Use `yolov8m.pt` or `yolov8l.pt`
   - Higher resolution: `FRAME_WIDTH = 1280`

3. **For two-wheeler focus:**
   - Enable `TWO_WHEELER_BOOST = True`
   - Lower `TWO_WHEELER_CONF_THRESHOLD`

---

## 🎬 Sample Videos for Testing

You can test with these types of traffic videos:
- Urban traffic intersection
- Highway traffic
- Parking lot surveillance
- Street camera footage

**Recommended sources:**
- YouTube (search "traffic camera footage")
- Pexels Videos
- Roadside camera recordings

---

## 📝 Notes

- Video loops automatically when using uploaded files
- All counts reset when switching modes
- Uploaded videos saved in `uploads/` folder
- Model downloads automatically on first run (~6MB)

---

## 💡 Tips for Best Results

1. **Lighting**: Ensure adequate lighting for detection
2. **Angle**: Position camera at 30-45° angle for best view
3. **Distance**: Optimal detection at 5-25 meters
4. **Resolution**: Higher resolution = better small vehicle detection
5. **Testing**: Use sample videos before live deployment

---

For questions or issues, refer to README.md or the project documentation.
