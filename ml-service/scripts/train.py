import os
import shutil
from pathlib import Path

import torch
import yaml
from ultralytics import YOLO


# ==================================================
# 1. PROJECT AND EXPERIMENT CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_CONFIG = PROJECT_ROOT / "ml-service" / "data.yaml"

MODEL_NAME = "yolov8n.pt"

EPOCHS = 20
IMAGE_SIZE = 640
BATCH_SIZE = -1
PATIENCE = 8
WORKERS = 2
SEED = 42

EXPERIMENT_NAME = "roadsight_baseline_20ep"

RUNS_DIR = PROJECT_ROOT / "runs" / "detect"


# ==================================================
# 2. CHECKPOINT CONFIGURATION
# ==================================================

BACKUP_PATH = os.getenv("ROADSIGHT_CHECKPOINT_DIR")

if not BACKUP_PATH:
    raise RuntimeError(
        "ROADSIGHT_CHECKPOINT_DIR is not configured. "
        "Configure Google Drive backup in Colab first."
    )

DRIVE_ROOT = Path("/content/drive/MyDrive")

if not DRIVE_ROOT.is_dir():
    raise RuntimeError(
        "Google Drive is not mounted. "
        "Mount Drive before starting training."
    )

BACKUP_DIR = Path(BACKUP_PATH).resolve()

if not BACKUP_DIR.is_relative_to(DRIVE_ROOT.resolve()):
    raise ValueError(
        "Checkpoint directory must be inside Google Drive."
    )

BACKUP_DIR.mkdir(parents=True, exist_ok=True)

# Set ROADSIGHT_RESUME=1 to resume from Drive's last.pt.
RESUME = os.getenv("ROADSIGHT_RESUME", "0").lower() in {
    "1", "true", "yes"
}

RESUME_CHECKPOINT = BACKUP_DIR / "last.pt"

BACKUP_FAILURES = {}


# ==================================================
# 3. DATASET VALIDATION
# ==================================================

def validate_dataset():
    if not DATA_CONFIG.exists():
        raise FileNotFoundError(
            f"Dataset configuration not found: {DATA_CONFIG}"
        )

    with open(DATA_CONFIG, "r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    dataset_root = Path(config["path"])

    for split in ["train", "val"]:
        image_dir = dataset_root / config[split]
        label_dir = image_dir.parent / "labels"

        if not image_dir.is_dir():
            raise FileNotFoundError(
                f"{split} image directory not found: {image_dir}"
            )

        if not label_dir.is_dir():
            raise FileNotFoundError(
                f"{split} label directory not found: {label_dir}"
            )

    if len(config["names"]) != 5:
        raise ValueError("Expected exactly five damage classes.")

    print("Dataset configuration validated.")
    print("Dataset root:", dataset_root)
    print("Classes:", config["names"])


# ==================================================
# 4. SAFE GOOGLE DRIVE BACKUP
# ==================================================

def backup_file(source: Path, destination: Path):
    """Copy a file through a temporary file to avoid partial backups."""

    if not source.exists():
        return

    temporary_file = destination.with_suffix(
        destination.suffix + ".tmp"
    )

    try:
        shutil.copy2(source, temporary_file)
        os.replace(temporary_file, destination)

        # Clear any previous failure for this destination.
        BACKUP_FAILURES.pop(destination.name, None)

        print(f"Backed up: {destination.name}")

    except Exception as error:
        BACKUP_FAILURES[destination.name] = str(error)

        print(
            f"WARNING: Could not back up "
            f"{destination.name}: {error}"
        )

        try:
            temporary_file.unlink(missing_ok=True)
        except OSError:
            pass


def backup_checkpoints(trainer):
    """Back up checkpoints after Ultralytics saves them."""

    weights_dir = Path(trainer.save_dir) / "weights"

    for filename in ["last.pt", "best.pt"]:
        backup_file(
            weights_dir / filename,
            BACKUP_DIR / filename
        )

    # Preserve experiment configuration and training history.
    run_dir = Path(trainer.save_dir)

    for filename in ["args.yaml", "results.csv"]:
        backup_file(
            run_dir / filename,
            BACKUP_DIR.parent / filename
        )


# ==================================================
# 5. MAIN TRAINING PIPELINE
# ==================================================

def main():

    validate_dataset()

    if not torch.cuda.is_available():
        raise RuntimeError(
            "CUDA GPU is unavailable. "
            "Select a GPU runtime in Google Colab."
        )

    print("GPU:", torch.cuda.get_device_name(0))

    # Choose fresh training or checkpoint recovery.
    if RESUME:
        if not RESUME_CHECKPOINT.exists():
            raise FileNotFoundError(
                f"Resume checkpoint not found: {RESUME_CHECKPOINT}"
            )

        print("Resuming from:", RESUME_CHECKPOINT)
        model = YOLO(str(RESUME_CHECKPOINT))

    else:
        print("Starting a fresh experiment from:", MODEL_NAME)
        model = YOLO(MODEL_NAME)

    # Register automatic checkpoint backup.
    model.add_callback("on_model_save", backup_checkpoints)

    print("Starting RoadSight training...")
    print("Resume mode:", RESUME)

    # Resume restores the saved training configuration.
    # Fresh training uses the configuration below.
    if RESUME:
        results = model.train(resume=True)

    else:
        results = model.train(
            data=str(DATA_CONFIG),
            epochs=EPOCHS,
            batch=BATCH_SIZE,
            imgsz=IMAGE_SIZE,
            patience=PATIENCE,
            optimizer="auto",
            seed=SEED,
            cache=False,
            val=True,
            device=0,
            workers=WORKERS,
            project=str(RUNS_DIR),
            name=EXPERIMENT_NAME,
            plots=True,
            save=True,
            exist_ok=False
        )

    # ==================================================
    # 6. FINAL EXPERIMENT BACKUP
    # ==================================================

    run_dir = Path(model.trainer.save_dir)

    for filename in ["args.yaml", "results.csv"]:
        backup_file(
            run_dir / filename,
            BACKUP_DIR.parent / filename
        )

    print("\nTraining process finished.")
    print("Experiment directory:", run_dir)
    print("Google Drive backup:", BACKUP_DIR.parent)

    if BACKUP_FAILURES:
        print("\nBACKUP ERRORS:")

        for filename, error in BACKUP_FAILURES.items():
            print(f"- {filename}: {error}")

        raise RuntimeError(
            "Training finished, but some experiment backups failed."
        )

    print("All backup operations completed successfully.")

    return results


if __name__ == "__main__":
    main()
