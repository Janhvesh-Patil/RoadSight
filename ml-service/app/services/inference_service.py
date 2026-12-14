import numpy as np
from ultralytics import YOLO

from app.schemas.prediction import (
    BoundingBox,
    Detection,
    PredictionResponse,
)

class InferenceError(Exception):
    """Raised when the object detection inference process fails."""

CONFIDENCE_THRESHOLD = 0.25


def predict_image(
        model: YOLO,
        image: np.ndarray,
) -> PredictionResponse:
    """Run road damage detection on an image."""

    try:
        results = model.predict(
            source=image,
            conf=CONFIDENCE_THRESHOLD,
            device="cpu",
            verbose=False,
        )
    except Exception as exc:
        raise InferenceError("YOLO inference failed.") from exc

    result = results[0]

    image_height, image_width = result.orig_shape

    detections = []

    if result.boxes is not None:
        for box in result.boxes:
            class_id = int(box.cls.item())
            confidence = float(box.conf.item())

            x1, y1, x2, y2 = box.xyxy[0].tolist()

            detection = Detection(
                class_id=class_id,
                class_name=result.names[class_id],
                confidence=confidence,
                bbox=BoundingBox(
                    x1=x1,
                    y1=y1,
                    x2=x2,
                    y2=y2,
                ),
            )

            detections.append(detection)

    return PredictionResponse(
        detection_count=len(detections),
        image_width=image_width,
        image_height=image_height,
        detections=detections,
    )
