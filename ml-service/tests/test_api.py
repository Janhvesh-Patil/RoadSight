from io import BytesIO
from unittest.mock import MagicMock, patch

from PIL import Image

from app.schemas.prediction import PredictionResponse

from app.services.inference_service import InferenceError

import cv2

from fastapi.testclient import TestClient

def create_test_image():
    image = Image.new("RGB", (100, 100), color="white")

    image_bytes = BytesIO()
    image.save(image_bytes, format="JPEG")
    image_bytes.seek(0)

    return image_bytes

def test_predict_endpoint_success(client, monkeypatch):
    expected_response = PredictionResponse(
        detection_count=1,
        image_width=100,
        image_height=100,
        detections=[],
    )

    mock_predict = MagicMock(return_value=expected_response)

    monkeypatch.setattr(
        "app.api.routes.predict_image",
        mock_predict,
    )

    image = create_test_image()

    response = client.post(
        "/predict",
        files={
            "file": ("test.jpg", image, "image/jpeg")
        },
    )

    assert response.status_code == 200
    assert response.json()["detection_count"] == 1
    assert response.json()["image_width"] == 100
    assert response.json()["image_height"] == 100

    mock_predict.assert_called_once()

def test_predict_endpoint_rejects_unsupported_file_type(client):
    response = client.post(
        "/predict",
        files={
            "file": ("test.txt", b"some text", "text/plain")
        },
    )

    assert response.status_code == 415
    assert response.json()["detail"] == (
        "Unsupported image format. Use JPEG, JPG, PNG or WebP."
    )

def test_predict_endpoint_rejects_empty_file(client):
    response = client.post(
        "/predict",
        files={
            "file": ("empty.jpg", b"", "image/jpeg")
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Uploaded image is empty."

def test_predict_endpoint_rejects_invalid_image_data(client):
    response = client.post(
        "/predict",
        files={
            "file": ("invalid.jpg", b"this is not an image", "image/jpeg")
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Uploaded file contains invalid image data."
    )

def test_predict_endpoint_rejects_mismatched_image_format(client):
    image = create_test_image()  # Creates an actual JPEG.

    response = client.post(
        "/predict",
        files={
            "file": ("test.png", image, "image/png")
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Image content does not match its declared format."
    )

def test_predict_endpoint_rejects_oversized_file(client, monkeypatch):
    monkeypatch.setattr(
        "app.api.routes.settings.max_file_size",
        100,
    )

    image = create_test_image()

    response = client.post(
        "/predict",
        files={
            "file": ("large.jpg", image, "image/jpeg")
        },
    )

    assert response.status_code == 413
    assert "maximum upload size" in response.json()["detail"]

def test_predict_endpoint_rejects_image_exceeding_pixel_limit(
        client, monkeypatch
):
    monkeypatch.setattr(
        "app.api.routes.settings.max_image_pixels",
        5000,
    )

    image = create_test_image()

    response = client.post(
        "/predict",
        files={
            "file": ("large_dimensions.jpg", image, "image/jpeg")
        },
    )

    assert response.status_code == 413
    assert response.json()["detail"] == (
        "Image exceeds the maximum allowed dimensions."
    )

def test_predict_endpoint_returns_503_when_model_unavailable(client):
    client.app.state.model = None

    image = create_test_image()

    response = client.post(
        "/predict",
        files={
            "file": ("test.jpg", image, "image/jpeg")
        },
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "The inference model is currently unavailable."
    )

def test_predict_endpoint_returns_500_when_inference_fails(
        client, monkeypatch
):
    def mock_predict_image(model, image):
        raise InferenceError("Simulated YOLO failure.")

    monkeypatch.setattr(
        "app.api.routes.predict_image",
        mock_predict_image,
    )

    image = create_test_image()

    response = client.post(
        "/predict",
        files={
            "file": ("test.jpg", image, "image/jpeg")
        },
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "An error occurred while processing the image."
    )

def test_predict_endpoint_rejects_missing_file(client):
    response = client.post("/predict")

    assert response.status_code == 422

def test_predict_endpoint_handles_opencv_decode_failure(client):
    image = create_test_image()

    with patch(
            "app.api.routes.cv2.imdecode",
            return_value=None,
    ):
        response = client.post(
            "/predict",
            files={
                "file": ("test.jpg", image, "image/jpeg")
            },
        )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Unable to decode the uploaded image."
    )

def test_predict_endpoint_handles_opencv_exception(client):
    image = create_test_image()

    with patch(
            "app.api.routes.cv2.imdecode",
            side_effect=cv2.error("Simulated OpenCV failure"),
    ):
        response = client.post(
            "/predict",
            files={
                "file": ("test.jpg", image, "image/jpeg")
            },
        )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Unable to decode the uploaded image."
    )

def test_application_lifespan():
    from app.main import app

    fake_model = object()

    with patch(
            "app.main.load_model",
            return_value=fake_model,
    ) as mock_load_model:

        with TestClient(app):
            mock_load_model.assert_called_once()
            assert app.state.model is fake_model

        assert not hasattr(app.state, "model")

def test_health_endpoint():
    from app.main import app

    with patch(
            "app.main.load_model",
            return_value=object(),
    ):
        with TestClient(app) as client:
            response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "RoadSight ML Inference Service",
    }