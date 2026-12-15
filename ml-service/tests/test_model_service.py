from unittest.mock import patch

import pytest

from app.services.model_service import load_model

def test_load_model_raises_error_when_checkpoint_missing():
    with patch("app.services.model_service.settings.model_path") as mock_path:
        mock_path.is_file.return_value = False

        with pytest.raises(FileNotFoundError):
            load_model()

def test_load_model_successfully():
    with (
        patch("app.services.model_service.settings.model_path") as mock_path,
        patch("app.services.model_service.YOLO") as mock_yolo,
    ):
        mock_path.is_file.return_value = True

        fake_model = mock_yolo.return_value

        result = load_model()

        mock_yolo.assert_called_once_with(str(mock_path))
        assert result is fake_model