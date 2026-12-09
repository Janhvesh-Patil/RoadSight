
import os
from pathlib import Path

import cv2
from dotenv import load_dotenv


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

dataset_path = os.getenv("ROADSIGHT_DATASET_DIR")

if not dataset_path:
    raise RuntimeError(
        "ROADSIGHT_DATASET_DIR is not configured. "
        "Please check your .env file."
    )

DATASET_DIR = Path(dataset_path).expanduser().resolve()

OUTPUT_DIR = PROJECT_ROOT / "runs" / "annotation_audit"

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

CLASS_NAMES = {
    0: "Longitudinal Crack",
    1: "Transverse Crack",
    2: "Alligator Crack",
    3: "Other Corruption",
    4: "Pothole",
}


# --------------------------------------------------
# 2. Find an image by its filename stem
# --------------------------------------------------

def find_image(image_dir: Path, stem: str):

    for extension in IMAGE_EXTENSIONS:
        image_path = image_dir / f"{stem}{extension}"

        if image_path.exists():
            return image_path

    return None


# --------------------------------------------------
# 3. Draw annotations on an image
# --------------------------------------------------

def draw_annotations(image, label_file: Path):

    image_height, image_width = image.shape[:2]

    with label_file.open("r", encoding="utf-8") as file:
        lines = file.readlines()

    for line_number, line in enumerate(lines, start=1):

        values = line.split()

        if len(values) != 5:
            continue

        try:
            class_value, x, y, width, height = map(float, values)

            if not all(
                    map(
                        lambda value: value == value
                                      and abs(value) != float("inf"),
                        [class_value, x, y, width, height]
                    )
            ):
                continue

            if not class_value.is_integer():
                continue

            class_id = int(class_value)

            if class_id not in CLASS_NAMES:
                continue

            if not all(0 <= value <= 1 for value in [x, y, width, height]):
                continue

            if width <= 0 or height <= 0:
                continue

        except ValueError:
            continue

        # Convert normalized centre coordinates into pixel corners.

        x_min = (x - width / 2) * image_width
        y_min = (y - height / 2) * image_height
        x_max = (x + width / 2) * image_width
        y_max = (y + height / 2) * image_height

        # Determine whether the original box crosses an image boundary.

        crosses_boundary = (
                x_min < 0
                or y_min < 0
                or x_max > image_width
                or y_max > image_height
        )

        # Clip coordinates for visualization only.

        x1 = max(0, min(image_width - 1, int(x_min)))
        y1 = max(0, min(image_height - 1, int(y_min)))
        x2 = max(0, min(image_width - 1, int(x_max)))
        y2 = max(0, min(image_height - 1, int(y_max)))

        # Red = boundary-crossing, Green = inside image.

        color = (0, 0, 255) if crosses_boundary else (0, 255, 0)

        cv2.rectangle(
            image,
            (x1, y1),
            (x2, y2),
            color,
            2
        )

        status = "EDGE" if crosses_boundary else "NORMAL"
        label = f"{class_id}: {CLASS_NAMES[class_id]} [{status}]"

        cv2.putText(
            image,
            label,
            (x1, max(20, y1 - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            color,
            1,
            cv2.LINE_AA
        )

    return image


# --------------------------------------------------
# 4. Generate sample visualizations
# --------------------------------------------------

def visualize_split(split: str, max_examples: int = 5):

    image_dir = DATASET_DIR / split / "images"
    label_dir = DATASET_DIR / split / "labels"

    output_dir = OUTPUT_DIR / split
    output_dir.mkdir(parents=True, exist_ok=True)

    generated = 0

    for label_file in sorted(label_dir.glob("*.txt")):

        if generated >= max_examples:
            break

        image_path = find_image(image_dir, label_file.stem)

        if image_path is None:
            continue

        image = cv2.imread(str(image_path))

        if image is None:
            continue

        with label_file.open("r", encoding="utf-8") as file:
            lines = file.readlines()

        has_boundary_crossing_box = False

        for line in lines:

            values = line.split()

            if len(values) != 5:
                continue

            try:
                class_value, x, y, width, height = map(float, values)

                if not class_value.is_integer():
                    continue

                if not all(
                        0 <= value <= 1
                        for value in [x, y, width, height]
                ):
                    continue

                if width <= 0 or height <= 0:
                    continue

            except ValueError:
                continue

            if (
                    x - width / 2 < 0
                    or y - height / 2 < 0
                    or x + width / 2 > 1
                    or y + height / 2 > 1
            ):
                has_boundary_crossing_box = True
                break

        if not has_boundary_crossing_box:
            continue

        annotated_image = draw_annotations(image, label_file)

        output_path = output_dir / f"{label_file.stem}_annotated.jpg"

        cv2.imwrite(str(output_path), annotated_image)

        print(f"Saved: {output_path}")

        generated += 1

    print(f"\n{split.upper()}: Generated {generated} visualizations.")


# --------------------------------------------------
# 5. Main
# --------------------------------------------------

def main():

    for split in ["train", "val"]:
        visualize_split(split, max_examples=5)

    print("\nAnnotation visualization completed.")
    print(f"Output directory: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
