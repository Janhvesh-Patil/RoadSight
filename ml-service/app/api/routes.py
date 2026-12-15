import logging

from io import BytesIO

import cv2
import numpy as np
from PIL import Image, UnidentifiedImageError

from fastapi import APIRouter, File, HTTPException, Request, UploadFile

from app.schemas.prediction import PredictionResponse
from app.services.inference_service import (
    InferenceError,
    predict_image,
)

from app.core.config import settings


logger = logging.getLogger(__name__)

router = APIRouter()

ALLOWED_CONTENT_TYPES = {
    "image/jpeg": "JPEG",
    "image/png": "PNG",
    "image/webp": "WEBP",
}


@router.post("/predict", response_model=PredictionResponse)
def predict(
        request: Request,
        file: UploadFile = File(...),
):
    try:
        # 1. Validate declared content type
        expected_format = ALLOWED_CONTENT_TYPES.get(file.content_type)

        if expected_format is None:
            raise HTTPException(
                status_code=415,
                detail="Unsupported image format. Use JPEG, JPG, PNG or WebP.",
            )

        # 2. Read upload with size limit
        image_bytes = file.file.read(settings.max_file_size + 1)

        if not image_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded image is empty.",
            )

        if len(image_bytes) > settings.max_file_size:
            raise HTTPException(
                status_code=413,
                detail=(
                    f"Image exceeds the maximum upload size of "
                    f"{settings.max_file_size / (1024 * 1024):g} MB."
                ),
            )

        # 3. Verify an actual image format using Pillow
        try:
            with Image.open(BytesIO(image_bytes)) as pil_image:
                if pil_image.format != expected_format:
                    raise HTTPException(
                        status_code=400,
                        detail="Image content does not match its declared format.",
                    )

                image_width, image_height = pil_image.size

                if image_width * image_height > settings.max_image_pixels:
                    raise HTTPException(
                        status_code=413,
                        detail="Image exceeds the maximum allowed dimensions.",
                    )

                pil_image.verify()

        except HTTPException:
            raise

        except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
            raise HTTPException(
                status_code=400,
                detail="Uploaded file contains invalid image data.",
            )

        # 4. Decode image using OpenCV
        image_array = np.frombuffer(image_bytes, dtype=np.uint8)

        try:
            image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
        except cv2.error:
            raise HTTPException(
                status_code=400,
                detail="Unable to decode the uploaded image.",
            )

        if image is None:
            raise HTTPException(
                status_code=400,
                detail="Unable to decode the uploaded image.",
            )

        # 5. Retrieve loaded model
        model = getattr(request.app.state, "model", None)

        if model is None:
            raise HTTPException(
                status_code=503,
                detail="The inference model is currently unavailable.",
            )

        # 6. Run inference
        try:
            return predict_image(model, image)

        except InferenceError:
            logger.exception("Road damage inference failed.")

            raise HTTPException(
                status_code=500,
                detail="An error occurred while processing the image.",
            )

    finally:
        file.file.close()
