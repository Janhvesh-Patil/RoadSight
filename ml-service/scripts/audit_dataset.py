import os
import math
from pathlib import Path
from collections import Counter
from dotenv import load_dotenv


# Locate the project root.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load environment variables from the project root.
load_dotenv(PROJECT_ROOT / ".env")

# Read and resolve the dataset location.
dataset_path = os.getenv("ROADSIGHT_DATASET_DIR")

if not dataset_path:
    raise RuntimeError(
        "ROADSIGHT_DATASET_DIR is not configured. "
        "Please check your .env file."
    )

DATASET_DIR = Path(dataset_path).expanduser().resolve()


def validate_dataset_directories():
    """Check whether the expected dataset directories exist."""

    required_directories = [
        DATASET_DIR / "train" / "images",
        DATASET_DIR / "train" / "labels",
        DATASET_DIR / "val" / "images",
        DATASET_DIR / "val" / "labels",
        DATASET_DIR / "test" / "images",
        ]

    missing_directories = []

    for directory in required_directories:
        if not directory.is_dir():
            missing_directories.append(directory)

    if missing_directories:
        print("Dataset directory validation failed.")

        for directory in missing_directories:
            print(f"Missing: {directory}")

        return False

    print("Dataset directory validation successful.")
    print(f"Dataset location: {DATASET_DIR}")

    return True


def get_image_files(directory: Path) -> list[Path]:
    """Return supported image files from a directory."""

    supported_extensions = {
        ".jpg", ".jpeg", ".png", ".bmp", ".webp"
    }

    return [
        file
        for file in directory.iterdir()
        if file.is_file() and file.suffix.lower() in supported_extensions
    ]


def validate_image_label_pairs(split: str) -> bool:
    """Check image-label correspondence for a dataset split."""

    image_dir = DATASET_DIR / split / "images"
    label_dir = DATASET_DIR / split / "labels"

    images = get_image_files(image_dir)
    labels = list(label_dir.glob("*.txt"))

    image_stems = [image.stem for image in images]
    label_stems = [label.stem for label in labels]

    image_counts = Counter(image_stems)
    label_stems_set = set(label_stems)
    image_stems_set = set(image_stems)

    missing_labels = image_stems_set - label_stems_set
    orphan_labels = label_stems_set - image_stems_set

    duplicate_image_stems = {
        stem for stem, count in image_counts.items() if count > 1
    }

    print(f"\n--- {split.upper()} SPLIT ---")
    print(f"Images: {len(images)}")
    print(f"Labels: {len(labels)}")
    print(f"Images without labels: {len(missing_labels)}")
    print(f"Labels without images: {len(orphan_labels)}")
    print(f"Duplicate image stems: {len(duplicate_image_stems)}")

    if missing_labels:
        print("Missing label examples:", sorted(missing_labels)[:5])

    if orphan_labels:
        print("Orphan label examples:", sorted(orphan_labels)[:5])

    if duplicate_image_stems:
        print(
            "Duplicate image stem examples:",
            sorted(duplicate_image_stems)[:5]
        )

    is_valid = (
            not missing_labels
            and not orphan_labels
            and not duplicate_image_stems
    )

    print("Result:", "PASSED" if is_valid else "FAILED")

    return is_valid



def validate_annotations(split: str):
    """Diagnose YOLO annotations and calculate class distribution."""

    label_dir = DATASET_DIR / split / "labels"

    class_names = {
        0: "Longitudinal Crack",
        1: "Transverse Crack",
        2: "Alligator Crack",
        3: "Other Corruption",
        4: "Pothole",
    }

    class_counts = Counter()

    total_annotations = 0
    valid_annotations = 0
    malformed_annotations = 0
    boundary_crossing_boxes = 0
    empty_label_files = 0

    boundary_examples = []
    malformed_examples = []

    for label_file in label_dir.glob("*.txt"):

        lines = label_file.read_text(encoding="utf-8").splitlines()
        lines = [line.strip() for line in lines if line.strip()]

        if not lines:
            empty_label_files += 1
            continue

        for line_number, line in enumerate(lines, start=1):

            total_annotations += 1
            values = line.split()

            error = None
            crosses_boundary = False

            if len(values) != 5:
                error = "Expected exactly 5 values"

            else:
                try:
                    class_value, x, y, width, height = map(float, values)

                    numbers = [class_value, x, y, width, height]

                    if not all(math.isfinite(value) for value in numbers):
                        error = "Non-finite value"

                    elif not class_value.is_integer():
                        error = "Class ID must be an integer"

                    else:
                        class_id = int(class_value)

                        if class_id not in class_names:
                            error = f"Invalid class ID: {class_id}"

                        elif not all(
                                0 <= value <= 1
                                for value in [x, y, width, height]
                        ):
                            error = "Coordinates outside normalized range"

                        elif width <= 0 or height <= 0:
                            error = "Non-positive bounding-box dimensions"

                        else:
                            x_min = x - width / 2
                            x_max = x + width / 2
                            y_min = y - height / 2
                            y_max = y + height / 2

                            crosses_boundary = (
                                    x_min < 0
                                    or x_max > 1
                                    or y_min < 0
                                    or y_max > 1
                            )

                except ValueError:
                    error = "Non-numeric annotation value"

            if error:
                malformed_annotations += 1

                if len(malformed_examples) < 5:
                    malformed_examples.append(
                        f"{label_file.name}, line {line_number}: {error}"
                    )

            else:
                valid_annotations += 1
                class_counts[class_id] += 1

                if crosses_boundary:
                    boundary_crossing_boxes += 1

                    if len(boundary_examples) < 5:
                        boundary_examples.append(
                            f"{label_file.name}, line {line_number}: "
                            f"x={x:.4f}, y={y:.4f}, "
                            f"w={width:.4f}, h={height:.4f}"
                        )

    print(f"\n--- {split.upper()} ANNOTATION DIAGNOSTICS ---")
    print(f"Total annotations: {total_annotations}")
    print(f"Malformed annotations: {malformed_annotations}")
    print(f"Valid normalized annotations: {valid_annotations}")
    print(f"Boundary-crossing boxes: {boundary_crossing_boxes}")
    print(f"Empty label files: {empty_label_files}")

    print("\nClass distribution:")

    for class_id, class_name in class_names.items():
        print(f"{class_id} - {class_name}: {class_counts[class_id]}")

    if malformed_examples:
        print("\nMalformed annotation examples:")

        for example in malformed_examples:
            print(example)

    if boundary_examples:
        print("\nBoundary-crossing annotation examples:")

        for example in boundary_examples:
            print(example)


def main():
    if not validate_dataset_directories():
        return

    train_valid = validate_image_label_pairs("train")
    val_valid = validate_image_label_pairs("val")

    print("\n--- DATASET CONSISTENCY SUMMARY ---")

    if train_valid and val_valid:
        print("Training and validation consistency checks passed.")
    else:
        print("Dataset consistency issues detected.")

    validate_annotations("train")
    validate_annotations("val")


if __name__ == "__main__":
    main()
