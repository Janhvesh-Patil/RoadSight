from pathlib import Path
from ultralytics import YOLO

model = YOLO("yolov8n.pt")

# Locate dataset configuration
DATA_CONFIG = Path(__file__).resolve().parent.parent / "data.yaml"

# Train the model
results = model.train(
    data=str(DATA_CONFIG),
    epochs=100,
    batch=-1,
    imgsz=640,
    patience=20,
    optimizer="auto",
    seed=42,
    cache=False,
    val=True,
    device=0,
    workers=2,
    project="runs/detect",
    name="roadsight_baseline",
    plots=True,
    save=True
)