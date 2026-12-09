
import os
import random
from pathlib import Path
from collections import defaultdict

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

CLASS_NAMES = {
    0: "Longitudinal Crack",
    1: "Transverse Crack",
    2: "Alligator Crack",
    3: "Other Corruption",
    4: "Pothole",
}

SAMPLE_SIZE = 5
RANDOM_SEED = 42


# --------------------------------------------------
# 2. Utility: calculate percentiles
# --------------------------------------------------

def get_percentile(values, percentile):

    if not values:
        return 0

    sorted_values = sorted(values)

    index = round((len(sorted_values) - 1) * percentile)

    return sorted_values[index]


# --------------------------------------------------
# 3. Analyse one dataset split
# --------------------------------------------------

def analyze_split(split):

    label_dir = DATASET_DIR / split / "labels"

    class_stats = defaultdict(
        lambda: {
            "count": 0,
            "boundary_crossings": 0,
            "widths": [],
            "heights": [],
            "areas": [],
        }
    )

    malformed_count = 0
    boundary_examples = []

    for label_file in label_dir.glob("*.txt"):

        lines = label_file.read_text(
            encoding="utf-8"
        ).splitlines()

        for line_number, line in enumerate(lines, start=1):

            values = line.split()

            if not values:
                continue

            if len(values) != 5:
                malformed_count += 1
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
                    malformed_count += 1
                    continue

                if not class_value.is_integer():
                    malformed_count += 1
                    continue

                class_id = int(class_value)

                if class_id not in CLASS_NAMES:
                    malformed_count += 1
                    continue

                if not all(
                        0 <= value <= 1
                        for value in [x, y, width, height]
                ):
                    malformed_count += 1
                    continue

                if width <= 0 or height <= 0:
                    malformed_count += 1
                    continue

            except ValueError:
                malformed_count += 1
                continue

            # Calculate bounding-box boundaries.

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

            stats = class_stats[class_id]

            stats["count"] += 1
            stats["widths"].append(width)
            stats["heights"].append(height)
            stats["areas"].append(width * height)

            if crosses_boundary:

                stats["boundary_crossings"] += 1

                boundary_examples.append(
                    (label_file.name, line_number, class_id)
                )

    # --------------------------------------------------
    # 4. Print results
    # --------------------------------------------------

    print(f"\n{'=' * 65}")
    print(f"{split.upper()} BOUNDING-BOX ANALYSIS")
    print(f"{'=' * 65}")

    print(f"Malformed annotations: {malformed_count}")

    total_boxes = sum(
        stats["count"] for stats in class_stats.values()
    )

    total_crossings = sum(
        stats["boundary_crossings"]
        for stats in class_stats.values()
    )

    print(f"Valid bounding boxes: {total_boxes}")
    print(f"Boundary-crossing boxes: {total_crossings}")

    print("\nCLASS-WISE STATISTICS")

    for class_id, class_name in CLASS_NAMES.items():

        stats = class_stats[class_id]

        count = stats["count"]

        if count == 0:
            continue

        crossing_count = stats["boundary_crossings"]

        crossing_percentage = (
                                      crossing_count / count
                              ) * 100

        print(f"\n{class_id} - {class_name}")
        print(f"  Bounding boxes: {count}")
        print(
            f"  Boundary crossings: {crossing_count} "
            f"({crossing_percentage:.2f}%)"
        )

        print(
            f"  Width:  median={get_percentile(stats['widths'], 0.50):.4f}, "
            f"10th percentile={get_percentile(stats['widths'], 0.10):.4f}, "
            f"90th percentile={get_percentile(stats['widths'], 0.90):.4f}"
        )

        print(
            f"  Height: median={get_percentile(stats['heights'], 0.50):.4f}, "
            f"10th percentile={get_percentile(stats['heights'], 0.10):.4f}, "
            f"90th percentile={get_percentile(stats['heights'], 0.90):.4f}"
        )

        print(
            f"  Area:   median={get_percentile(stats['areas'], 0.50):.6f}, "
            f"10th percentile={get_percentile(stats['areas'], 0.10):.6f}, "
            f"90th percentile={get_percentile(stats['areas'], 0.90):.6f}"
        )

    # --------------------------------------------------
    # 5. Select random boundary-crossing examples
    # --------------------------------------------------

    print("\nRANDOM BOUNDARY-CROSSING SAMPLES")

    random.seed(RANDOM_SEED)

    sample_count = min(SAMPLE_SIZE, len(boundary_examples))

    samples = random.sample(boundary_examples, sample_count)

    if not samples:
        print("No boundary-crossing examples found.")

    for filename, line_number, class_id in samples:

        print(
            f"  {filename}, line {line_number}, "
            f"class {class_id} ({CLASS_NAMES[class_id]})"
        )


# --------------------------------------------------
# 6. Main
# --------------------------------------------------

def main():

    for split in ["train", "val"]:
        analyze_split(split)

    print("\nBounding-box analysis completed.")


if __name__ == "__main__":
    main()
