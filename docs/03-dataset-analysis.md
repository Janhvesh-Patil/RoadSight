
# RoadSight — Dataset Analysis

## 1. Dataset Source

The dataset was obtained from the Crackathon dataset hosted on Kaggle.

Dataset: https://www.kaggle.com/datasets/anulayakhare/crackathon-data/data

It contains road images with YOLO-format object detection annotations.

## 2. Dataset Structure

| Split | Images | Label Files |
|---|---:|---:|
| Train | 26,385 | 26,385 |
| Validation | 6,000 | 6,000 |
| Test | 6,000 | Unlabelled |
| **Total** | **38,385** | **32,385** |

The test split contains images without ground-truth labels.

## 3. Detection Classes

| Class ID | Class Name |
|---:|---|
| 0 | Longitudinal Crack |
| 1 | Transverse Crack |
| 2 | Alligator Crack |
| 3 | Other Corruption |
| 4 | Pothole |

## 4. Annotation Format

Annotations follow the YOLO bounding-box format:

`class_id x_center y_center width height`

Coordinates and dimensions are normalized relative to image width and height.

Each annotation line represents one labelled object.

## 5. Dataset Consistency Audit

Both training and validation splits passed the following checks:

- Every image has a corresponding label file.
- No orphan label files were found.
- No duplicate image stems were found.

## 6. Annotation Validation

| Metric | Train | Validation |
|---|---:|---:|
| Total annotations | 44,895 | 10,443 |
| Malformed annotations after correction | 0 | 0 |
| Valid annotations | 44,894 | 10,443 |
| Boundary-crossing boxes | 2,281 | 497 |
| Empty label files | 8,073 | 1,792 |

One malformed training annotation was identified in `008048.txt`, line 4. Its bounding-box width was zero. The invalid annotation was removed after inspecting the corresponding image.

Empty label files were retained because they can represent images without annotated damage.

Boundary-crossing boxes were retained. Visual inspection of representative samples showed that several corresponded to road damage extending beyond image boundaries. No automatic clipping was performed.

## 7. Class Distribution

### Training

| Class | Bounding Boxes |
|---|---:|
| Longitudinal Crack | 17,807 |
| Transverse Crack | 8,133 |
| Alligator Crack | 7,223 |
| Other Corruption | 7,281 |
| Pothole | 4,450 |

### Validation

| Class | Bounding Boxes |
|---|---:|
| Longitudinal Crack | 4,093 |
| Transverse Crack | 1,830 |
| Alligator Crack | 1,698 |
| Other Corruption | 1,737 |
| Pothole | 1,085 |

Longitudinal Crack is the most represented class, while Pothole is the least represented class.

Class imbalance will be considered during model evaluation.

## 8. Bounding-Box Analysis

Median normalized bounding-box areas:

| Class | Train | Validation |
|---|---:|---:|
| Longitudinal Crack | 0.011703 | 0.011924 |
| Transverse Crack | 0.010731 | 0.011021 |
| Alligator Crack | 0.083056 | 0.080750 |
| Other Corruption | 0.026730 | 0.023917 |
| Pothole | 0.005200 | 0.005712 |

Training and validation distributions are broadly similar across the five classes.

## 9. Dataset Preparation Decisions

1. Retain the original train, validation and test splits.
2. Retain empty label files.
3. Remove the single malformed annotation.
4. Retain boundary-crossing annotations without modifying their coordinates.
5. Preserve the original class mapping.
6. Evaluate class-wise performance during model training.

## 10. Limitations

- Boundary-crossing annotations were sampled for visual inspection, not exhaustively verified.
- The test split has no ground-truth labels, so it cannot be used for standard supervised evaluation.
- Class imbalance may affect model performance, particularly for Pothole detection.
