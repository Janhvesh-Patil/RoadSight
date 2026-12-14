from pathlib import Path

from ultralytics import YOLO


MODEL_PATH = (
        Path(__file__).resolve().parents[2]
        / "artifacts"
        / "baseline_v1"
        / "best.pt"
)


def load_model() -> YOLO:
    """Load the trained YOLO model from the local artifacts directory."""

    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"Model checkpoint not found: {MODEL_PATH}"
        )

    model = YOLO(str(MODEL_PATH))

    return model
