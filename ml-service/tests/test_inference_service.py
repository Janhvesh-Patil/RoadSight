from unittest.mock import MagicMock

import numpy as np
import pytest

from app.services.inference_service import (
    InferenceError,
    predict_image,
)

def test_predict_image_with_detections():
    model = MagicMock()

    box = MagicMock()
    box.cls.item.return_value = 4
    box.conf.item.return_value = 0.91
    box.xyxy.__getitem__.return_value.tolist.return_value = [
        100.0, 150.0, 300.0, 350.0
    ]

    result = MagicMock()
    result.orig_shape = (720, 1280)
    result.names = {
        0: "Longitudinal Crack",
        1: "Transverse Crack",
        2: "Alligator Crack",
        3: "Other Corruption",
        4: "Pothole",
    }
    result.boxes = [box]

    model.predict.return_value = [result]

    image = np.zeros((720, 1280, 3), dtype=np.uint8)

    response = predict_image(model, image)

    assert response.detection_count == 1
    assert response.image_width == 1280
    assert response.image_height == 720

    detection = response.detections[0]

    assert detection.class_id == 4
    assert detection.class_name == "Pothole"
    assert detection.confidence == pytest.approx(0.91)
    assert detection.bbox.x1 == 100.0
    assert detection.bbox.y1 == 150.0
    assert detection.bbox.x2 == 300.0
    assert detection.bbox.y2 == 350.0

    model.predict.assert_called_once()

def test_predict_image_with_no_detections():
    model = MagicMock()

    result = MagicMock()
    result.orig_shape = (720, 1280)
    result.names = {}
    result.boxes = []

    model.predict.return_value = [result]

    image = np.zeros((720, 1280, 3), dtype=np.uint8)

    response = predict_image(model, image)

    assert response.detection_count == 0
    assert response.image_width == 1280
    assert response.image_height == 720
    assert response.detections == []

def test_predict_image_raises_inference_error():
    model = MagicMock()
    model.predict.side_effect = RuntimeError("Simulated YOLO failure")

    image = np.zeros((720, 1280, 3), dtype=np.uint8)

    with pytest.raises(InferenceError, match="YOLO inference failed"):
        predict_image(model, image)

def test_predict_image_when_boxes_are_none():
    model = MagicMock()

    result = MagicMock()
    result.orig_shape = (720, 1280)
    result.names = {}
    result.boxes = None

    model.predict.return_value = [result]

    image = np.zeros((720, 1280, 3), dtype=np.uint8)

    response = predict_image(model, image)

    assert response.detection_count == 0
    assert response.image_width == 1280
    assert response.image_height == 720
    assert response.detections == []