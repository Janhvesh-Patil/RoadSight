from ultralytics import YOLO

from app.core.config import settings

def load_model() -> YOLO:
    """Load the trained YOLO model from the configured path."""
    if not settings.model_path.is_file():
        raise FileNotFoundError(
            f"Model checkpoint not found: {settings.model_path}"
        )

    return YOLO(str(settings.model_path))
