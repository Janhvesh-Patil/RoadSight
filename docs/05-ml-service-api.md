# RoadSight ML Inference Service — API Contract

## 1. Overview

The RoadSight ML Inference Service is a Python FastAPI application responsible for detecting road damage in uploaded images using a trained YOLOv8 model.

Spring Boot communicates with this service through REST APIs.

**Base URL (local development):** `http://localhost:8000`

## 2. Health Check

### `GET /health`

Checks whether the ML service is responding.

**Successful response — 200 OK**

```json
{
  "status": "healthy",
  "service": "RoadSight ML Inference Service"
}
```

Note: This endpoint currently checks service availability, not model readiness.

## 3. Road Damage Prediction

### `POST /predict`

Accepts an image and returns detected road damage objects.

**Request format:** `multipart/form-data`

| Parameter | Type | Required | Description |
|---|---|---|---|
| file | File | Yes | Road image in JPEG, PNG, or WebP format |

**Example request using cURL:**

```bash
curl -X POST "http://localhost:8000/predict" \
  -F "file=@road_image.jpg"
```

### Successful response — 200 OK

**Content-Type:** `application/json`

```json
{
  "detection_count": 1,
  "image_width": 1280,
  "image_height": 720,
  "detections": [
    {
      "class_id": 4,
      "class_name": "Pothole",
      "confidence": 0.91,
      "bbox": {
        "x1": 100.0,
        "y1": 150.0,
        "x2": 300.0,
        "y2": 350.0
      }
    }
  ]
}
```

### Response field definitions

| Field | Type | Description |
|---|---|---|
| detection_count | Integer | Number of detected objects |
| image_width | Integer | Original image width in pixels |
| image_height | Integer | Original image height in pixels |
| detections | Array | Collection of detected road damage objects |
| class_id | Integer | Numeric class identifier |
| class_name | String | Predicted road damage category |
| confidence | Float | Model confidence score between 0 and 1 |
| bbox | Object | Bounding-box coordinates |
| x1, y1 | Float | Top-left coordinates |
| x2, y2 | Float | Bottom-right coordinates |

### Supported damage classes

| Class ID | Class name |
|---|---|
| 0 | Longitudinal Crack |
| 1 | Transverse Crack |
| 2 | Alligator Crack |
| 3 | Other Corruption |
| 4 | Pothole |

Bounding-box coordinates are expressed in pixels relative to the original image, with the origin at the top-left corner.

## 4. Error Responses

| HTTP Status | Condition | Response detail |
|---|---|---|
| 400 | Empty upload | Uploaded image is empty. |
| 400 | Invalid image data | Uploaded file contains invalid image data. |
| 400 | Image format mismatch | Image content does not match its declared format. |
| 400 | Image decoding failure | Unable to decode the uploaded image. |
| 413 | File exceeds upload limit | Image exceeds the maximum upload size. |
| 413 | Image exceeds pixel limit | Image exceeds the maximum allowed dimensions. |
| 415 | Unsupported media type | Unsupported image format. |
| 422 | Missing required file | FastAPI request validation error. |
| 500 | Inference failure | An error occurred while processing the image. |
| 503 | Model unavailable | The inference model is currently unavailable. |

Error response example:

```json
{
  "detail": "An error occurred while processing the image."
}
```

## 5. Configuration

The service uses environment-based configuration with the `ROADSIGHT_` prefix.

| Configuration | Default | Description |
|---|---|---|
| CONFIDENCE_THRESHOLD | 0.25 | Minimum detection confidence |
| MAX_FILE_SIZE | 10485760 | Maximum upload size in bytes (10 MB) |
| MAX_IMAGE_PIXELS | 20000000 | Maximum image pixel count |
| MODEL_PATH | Baseline v1 checkpoint path | YOLO model checkpoint |
| INFERENCE_DEVICE | cpu | Inference execution device |

## 6. Important Integration Notes

- Spring Boot is responsible for user authentication, authorization, image storage, database persistence, and maintenance workflows.
- Spring Boot sends validated image uploads to the ML service for inference.
- The ML service returns predictions; it does not persist inspection or maintenance records.
- Severity assessment is performed by a human reviewer, not predicted by this model.
- The ML service does not calculate maintenance priority.
- The model returns detection coordinates in the original image's pixel coordinate system.
- Model inference failures are logged internally, while API consumers receive sanitized error responses.

## 7. API Documentation Interface

FastAPI automatically generates interactive API documentation.

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI schema: `http://localhost:8000/openapi.json`

## 8. Testing the API

### 8.1 Start the service

From the `ml-service` directory, activate the virtual environment and run:

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The service loads the YOLO model during application startup.

### 8.2 Interactive API testing

Open Swagger UI:

`http://localhost:8000/docs`

Use the interface to:

1. Execute `GET /health` and verify the service responds with HTTP 200.
2. Execute `POST /predict`.
3. Select a valid JPEG, PNG, or WebP road image.
4. Execute the request.
5. Verify the response contains the image dimensions, detection count, class information, confidence scores, and bounding-box coordinates.

### 8.3 Command-line testing

```powershell
curl.exe -X POST "http://127.0.0.1:8000/predict" -F "file=@road_image.jpg"
```

Replace `road_image.jpg` with the path to an actual image.

### 8.4 Automated testing

The service uses pytest, FastAPI TestClient, and pytest-cov.

Run all automated tests from the `ml-service` directory:

```powershell
pytest --cov=app --cov-branch --cov-report=term-missing -v
```

**Latest automated test results:**

| Metric | Result |
|---|---:|
| Tests passed | 24 |
| Tests failed | 0 |
| Line coverage | 100% |
| Branch coverage | 100% |

These results represent the automated test suite. They do not establish production readiness or guarantee model prediction accuracy.

### 8.5 Testing scope

Automated tests cover configuration validation, model loading, inference behavior, API validation, invalid uploads, file-size and image-pixel limits, error handling, application lifespan, and health checks.

#### Runtime smoke-test results

The service was tested using the actual YOLOv8 model checkpoint and real road images.

| Test scenario | Result |
|---|---|
| Model checkpoint loading | Passed |
| Application startup | Passed |
| Health endpoint (`GET /health`) | Passed — HTTP 200 |
| Image containing road damage | Passed — Alligator Crack detected |
| Image without detected damage | Passed — zero detections |
| Prediction response | Passed — HTTP 200 |

**Sample inference results:**

- Road damage image: 1 Alligator Crack detection with approximately 54.77% confidence.
- Image without detected damage: 0 detections, with an empty detections array.

These runtime tests verify that the actual model can process uploaded images and return valid API responses. They are smoke tests, not a statistically representative evaluation of model accuracy.

The model's quantitative performance is documented separately in [04-model-evaluation.md](04-model-evaluation.md).
