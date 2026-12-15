from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


ML_SERVICE_ROOT = Path(__file__).resolve().parents[2]
PROJECT_ROOT = ML_SERVICE_ROOT.parent


class Settings(BaseSettings):
    confidence_threshold: float = Field(default=0.25, ge=0.0, le=1.0)
    max_file_size: int = Field(default=10 * 1024 * 1024, gt=0)
    max_image_pixels: int = Field(default=20_000_000, gt=0)

    model_path: Path = (
            ML_SERVICE_ROOT / "artifacts" / "baseline_v1" / "best.pt"
    )

    inference_device: str = "cpu"

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        env_prefix="ROADSIGHT_",
        extra="ignore",
    )


settings = Settings()