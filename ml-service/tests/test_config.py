import pytest
from pydantic import ValidationError

from app.core.config import Settings

def test_default_settings(monkeypatch):
    monkeypatch.delenv("ROADSIGHT_CONFIDENCE_THRESHOLD", raising=False)
    monkeypatch.delenv("ROADSIGHT_MAX_FILE_SIZE", raising=False)
    monkeypatch.delenv("ROADSIGHT_MAX_IMAGE_PIXELS", raising=False)
    monkeypatch.delenv("ROADSIGHT_INFERENCE_DEVICE", raising=False)

    settings = Settings(_env_file=None)

    assert settings.confidence_threshold == 0.25
    assert settings.max_file_size == 10 * 1024 * 1024
    assert settings.max_image_pixels == 20_000_000
    assert settings.inference_device == "cpu"

def test_environment_variable_overrides(monkeypatch):
    monkeypatch.setenv("ROADSIGHT_CONFIDENCE_THRESHOLD", "0.40")
    monkeypatch.setenv("ROADSIGHT_MAX_FILE_SIZE", "5242880")
    monkeypatch.setenv("ROADSIGHT_INFERENCE_DEVICE", "cpu")

    settings = Settings(_env_file=None)

    assert settings.confidence_threshold == 0.40
    assert settings.max_file_size == 5242880
    assert settings.inference_device == "cpu"

def test_invalid_confidence_threshold():
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            confidence_threshold=1.5,
        )

def test_invalid_upload_limits():
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            max_file_size=0,
        )

    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            max_image_pixels=-100,
        )