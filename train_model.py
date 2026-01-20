"""
Vehicle Detection Model Training Script
========================================
Fine-tune YOLOv8 on UVH-26 Vehicle Dataset for improved detection
Focuses on better two-wheeler (bicycle, motorcycle, scooter) detection
"""

import os
from ultralytics import YOLO
import yaml
import shutil
from pathlib import Path

# Training Configuration
TRAINING_CONFIG = {
    "base_model": "yolov8n.pt",  # Start with nano model
    "epochs": 100,
    "imgsz": 640,
    "batch": 16,
    "device": 0,  # GPU if available, else CPU
    "patience": 20,
    "save_period": 10,
    "workers": 8,
    "project": "vehicle_detection",
    "name": "traffic_signal_model"
}

# Vehicle classes mapping for UVH-26 dataset
VEHICLE_CLASSES = [
    'bicycle',
    'motorcycle', 
    'scooter',
    'autorickshaw',
    'car',
    'van',
    'minibus',
    'bus',
    'truck',
    'tractor',
    'ambulance',
    'firetruck',
    'police',
    'others'
]


def create_dataset_yaml():
    """
    Create dataset configuration file for training.
    """
    print("📝 Creating dataset configuration...")
    
    # Dataset structure
    dataset_config = {
        'path': str(Path.cwd() / 'dataset'),  # Dataset root directory
        'train': 'images/train',
        'val': 'images/val',
        'test': 'images/test',
        'names': {i: name for i, name in enumerate(VEHICLE_CLASSES)},
        'nc': len(VEHICLE_CLASSES)
    }
    
    # Create dataset directory structure
    dataset_path = Path(dataset_config['path'])
    for split in ['train', 'val', 'test']:
        (dataset_path / 'images' / split).mkdir(parents=True, exist_ok=True)
        (dataset_path / 'labels' / split).mkdir(parents=True, exist_ok=True)
    
    # Save YAML
    yaml_path = dataset_path / 'dataset.yaml'
    with open(yaml_path, 'w') as f:
        yaml.dump(dataset_config, f, default_flow_style=False)
    
    print(f"✅ Dataset config saved to: {yaml_path}")
    return yaml_path


def download_uvh26_dataset():
    """
    Download and prepare UVH-26 dataset from HuggingFace.
    Note: You'll need to manually download the dataset from:
    https://huggingface.co/datasets/iisc-aim/UVH-26
    """
    print("\n" + "="*60)
    print("📦 UVH-26 Dataset Setup Instructions")
    print("="*60)
    print("\nPlease follow these steps to prepare the dataset:\n")
    print("1. Visit: https://huggingface.co/datasets/iisc-aim/UVH-26")
    print("2. Download the dataset files")
    print("3. Extract to: ./dataset/")
    print("4. Organize into this structure:")
    print("   dataset/")
    print("   ├── images/")
    print("   │   ├── train/")
    print("   │   ├── val/")
    print("   │   └── test/")
    print("   └── labels/")
    print("       ├── train/")
    print("       ├── val/")
    print("       └── test/")
    print("\n5. Convert annotations to YOLO format (one .txt per image)")
    print("   Format: <class_id> <x_center> <y_center> <width> <height>")
    print("   All values normalized to [0, 1]")
    print("\n" + "="*60)
    
    response = input("\nHave you prepared the dataset? (yes/no): ")
    return response.lower() == 'yes'


def train_model(dataset_yaml_path):
    """
    Train YOLOv8 model on vehicle dataset.
    """
    print("\n" + "="*60)
    print("🚀 Starting Model Training")
    print("="*60)
    
    # Load base model
    print(f"\n📥 Loading base model: {TRAINING_CONFIG['base_model']}")
    model = YOLO(TRAINING_CONFIG['base_model'])
    
    print("\n⚙️ Training Configuration:")
    for key, value in TRAINING_CONFIG.items():
        print(f"  {key}: {value}")
    
    print("\n🏋️ Training in progress...")
    print("This may take several hours depending on your hardware.\n")
    
    # Train the model
    results = model.train(
        data=str(dataset_yaml_path),
        epochs=TRAINING_CONFIG['epochs'],
        imgsz=TRAINING_CONFIG['imgsz'],
        batch=TRAINING_CONFIG['batch'],
        device=TRAINING_CONFIG['device'],
        patience=TRAINING_CONFIG['patience'],
        save_period=TRAINING_CONFIG['save_period'],
        workers=TRAINING_CONFIG['workers'],
        project=TRAINING_CONFIG['project'],
        name=TRAINING_CONFIG['name'],
        exist_ok=True,
        pretrained=True,
        optimizer='Adam',
        lr0=0.001,
        momentum=0.937,
        weight_decay=0.0005,
        warmup_epochs=3.0,
        box=7.5,
        cls=0.5,
        dfl=1.5,
        # Augmentation for better two-wheeler detection
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
        degrees=0.0,
        translate=0.1,
        scale=0.5,
        shear=0.0,
        perspective=0.0,
        flipud=0.0,
        fliplr=0.5,
        mosaic=1.0,
        mixup=0.0,
        copy_paste=0.0
    )
    
    print("\n✅ Training completed!")
    return model


def evaluate_model(model, dataset_yaml_path):
    """
    Evaluate the trained model.
    """
    print("\n" + "="*60)
    print("📊 Model Evaluation")
    print("="*60)
    
    results = model.val(data=str(dataset_yaml_path))
    
    print("\n📈 Validation Results:")
    print(f"  mAP50: {results.box.map50:.4f}")
    print(f"  mAP50-95: {results.box.map:.4f}")
    print(f"  Precision: {results.box.mp:.4f}")
    print(f"  Recall: {results.box.mr:.4f}")
    
    return results


def export_model(model):
    """
    Export model to different formats for deployment.
    """
    print("\n" + "="*60)
    print("📦 Exporting Model")
    print("="*60)
    
    # Export to ONNX for faster inference
    model.export(format='onnx', simplify=True)
    print("✅ Exported to ONNX format")
    
    # Export to TorchScript
    model.export(format='torchscript')
    print("✅ Exported to TorchScript format")
    
    print("\n💾 Model files saved in: ./vehicle_detection/traffic_signal_model/weights/")


def test_on_sample_images(model):
    """
    Test the trained model on sample images.
    """
    print("\n" + "="*60)
    print("🧪 Testing on Sample Images")
    print("="*60)
    
    test_dir = Path('dataset/images/test')
    if not test_dir.exists():
        print("⚠️ Test directory not found. Skipping test.")
        return
    
    # Get sample images
    test_images = list(test_dir.glob('*.jpg'))[:5]
    
    if not test_images:
        print("⚠️ No test images found. Skipping test.")
        return
    
    print(f"\n📸 Testing on {len(test_images)} sample images...")
    
    for img_path in test_images:
        results = model.predict(
            source=str(img_path),
            save=True,
            conf=0.25,
            iou=0.45,
            show_labels=True,
            show_conf=True
        )
        print(f"  ✓ Processed: {img_path.name}")
    
    print("\n✅ Test results saved in: runs/detect/predict/")


def create_demo_inference_script():
    """
    Create a simple inference script for testing the model.
    """
    inference_code = '''"""
Demo inference script for trained vehicle detection model
"""

from ultralytics import YOLO
import cv2

# Load trained model
model = YOLO('vehicle_detection/traffic_signal_model/weights/best.pt')

# Test on image
results = model.predict(
    source='test_image.jpg',  # Replace with your image
    save=True,
    conf=0.3,  # Lower confidence for two-wheelers
    iou=0.45,
    show_labels=True,
    show_conf=True,
    line_width=2
)

# Display results
for r in results:
    print(f"Detected {len(r.boxes)} vehicles")
    for box in r.boxes:
        cls = int(box.cls[0])
        conf = float(box.conf[0])
        print(f"  - {model.names[cls]}: {conf:.2f}")
'''
    
    with open('demo_inference.py', 'w') as f:
        f.write(inference_code)
    
    print("📝 Created demo_inference.py for testing")


def main():
    """
    Main training pipeline.
    """
    print("\n" + "="*60)
    print("🚦 VEHICLE DETECTION MODEL TRAINING")
    print("   Intelligent Traffic Signal System")
    print("="*60)
    
    # Step 1: Check dataset availability
    if not download_uvh26_dataset():
        print("\n⚠️ Dataset not ready. Please prepare the dataset first.")
        print("Alternative: Using pre-trained COCO model with fine-tuned parameters")
        print("\nTo train without custom dataset, we'll optimize YOLO parameters")
        print("for better two-wheeler detection using the base model.")
        return
    
    # Step 2: Create dataset configuration
    dataset_yaml = create_dataset_yaml()
    
    # Step 3: Train model
    model = train_model(dataset_yaml)
    
    # Step 4: Evaluate model
    evaluate_model(model, dataset_yaml)
    
    # Step 5: Test on samples
    test_on_sample_images(model)
    
    # Step 6: Export model
    export_model(model)
    
    # Step 7: Create inference script
    create_demo_inference_script()
    
    print("\n" + "="*60)
    print("✅ TRAINING COMPLETE!")
    print("="*60)
    print("\n📍 Next Steps:")
    print("1. Find best model at: vehicle_detection/traffic_signal_model/weights/best.pt")
    print("2. Update config.py with: YOLO_MODEL = 'vehicle_detection/traffic_signal_model/weights/best.pt'")
    print("3. Restart the application to use the new model")
    print("\n" + "="*60)


if __name__ == "__main__":
    main()
