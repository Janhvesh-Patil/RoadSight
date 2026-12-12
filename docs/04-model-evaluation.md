# RoadSight — Model Evaluation: Baseline v1

## 1. Overview

This document records the evaluation of the first RoadSight road damage detection model.

The objective was to establish a measurable baseline before integrating the model into the RoadSight application.

**Model:** YOLOv8n  
**Task:** Object detection  
**Dataset:** Randomized Crackathon Road Damage Dataset (RDD2022-derived)  
**Evaluation environment:** Kaggle Notebook, NVIDIA Tesla T4 GPU  
**Evaluation date:** December 2026  
**Model version:** Baseline v1

The model detects five road damage categories:

1. Longitudinal Crack
2. Transverse Crack
3. Alligator Crack
4. Other Corruption
5. Pothole

## 2. Model Configuration

| Parameter | Configuration |
|---|---|
| Architecture | YOLOv8n |
| Pretrained weights | `yolov8n.pt` |
| Input image size | 640 × 640 |
| Training epochs | 20 |
| Batch size | 55 (automatically selected) |
| Optimizer | AdamW |
| Early stopping patience | 8 |
| Random seed | 42 |
| Data fraction | 1.0 (100%) |
| Training images | 26,385 |
| Validation images | 6,000 |
| Training device | NVIDIA Tesla T4 |

The model uses pretrained YOLOv8n weights and was fine-tuned on the RoadSight dataset.

The training process was initially interrupted by Google Colab GPU availability limitations. Training was subsequently resumed using the saved checkpoint in Kaggle.

The final evaluation used the saved `best.pt` checkpoint.

## 3. Dataset Used for Evaluation

The validation split contained:

| Metric | Count |
|---|---:|
| Validation images | 6,000 |
| Ground-truth annotations | 10,443 |
| Images without annotations | 1,792 |

The validation dataset was scanned successfully, with no corrupt images reported by Ultralytics.

The test split contains 6,000 images without ground-truth labels. It was not used for this evaluation.

## 4. Overall Evaluation Results

The following metrics were obtained using the validation dataset.

| Metric | Result |
|---|---:|
| Precision | 57.83% |
| Recall | 52.61% |
| mAP@50 | 54.31% |
| mAP@50–95 | 28.65% |

### 4.1 Metric Interpretation

**Precision:** Measures the proportion of predicted detections that are correct.

**Recall:** Measures the proportion of actual annotated objects that the model successfully detects.

**mAP@50:** Mean Average Precision at an Intersection over Union (IoU) threshold of 0.50.

**mAP@50–95:** Mean Average Precision averaged across IoU thresholds from 0.50 to 0.95, in increments of 0.05.

The difference between mAP@50 and mAP@50–95 indicates that localization performance decreases under stricter bounding-box overlap requirements.

## 5. Class-wise Evaluation

The model's performance across the five road damage categories is shown below.

| Class | Precision | Recall | mAP@50 | mAP@50–95 |
|---|---:|---:|---:|---:|
| Longitudinal Crack | 57.0% | 48.5% | 50.7% | 27.4% |
| Transverse Crack | 57.0% | 50.2% | 51.6% | 24.5% |
| Alligator Crack | 62.5% | 57.5% | 61.8% | 32.7% |
| Other Corruption | 61.4% | 68.7% | 68.6% | 41.8% |
| Pothole | 51.2% | 38.1% | 38.9% | 16.8% |

### 5.1 Observations

- **Other Corruption** achieved the highest mAP@50 at 68.6%.
- **Alligator Crack** achieved an mAP@50 of 61.8%, making it the second strongest category.
- Longitudinal and Transverse Cracks achieved similar detection performance.
- **Pothole** was the weakest category, with an mAP@50 of 38.9% and recall of 38.1%.

Potholes were also the least represented class in the training dataset, with 4,450 annotations in the original dataset audit. Class imbalance is a possible contributing factor, but further investigation is required to establish the cause.

## 6. Confusion Matrix Analysis

The evaluation generated both standard and normalized confusion matrices.

These matrices provide additional information about:
- Correctly classified detections.
- Confusion between damage categories.
- False-positive detections.
- Missed objects represented through the background category.

The matrices should be interpreted alongside the class-wise metrics and visual prediction inspection.

**Generated artifacts:**
- `confusion_matrix.png`
- `confusion_matrix_normalized.png`

## 7. Inference Performance

The validation evaluation reported the following average processing times on an NVIDIA Tesla T4 GPU:

| Operation | Average time per image |
|---|---:|
| Preprocessing | 0.8 ms |
| Inference | 4.0 ms |
| Postprocessing | 0.6 ms |

A separate prediction visualization experiment on 12 validation images reported approximately:

- Preprocessing: 1.6 ms/image
- Inference: 5.5 ms/image
- Postprocessing: 0.5 ms/image

These are GPU inference measurements, not end-to-end application response times. Image upload, network communication, backend processing and database operations have not yet been included.

## 8. Prediction Visualization

A sample of 12 validation images was selected using a fixed random seed and processed using the `best.pt` checkpoint.

Prediction configuration:

| Parameter | Value |
|---|---|
| Input size | 640 |
| Confidence threshold | 0.25 |
| IoU threshold | 0.70 |
| Device | NVIDIA Tesla T4 |
| Sample size | 12 images |

The experiment demonstrated that the model can produce detections across the five supported categories and can return multiple detections for an image.

Some images produced no detections. These cases require comparison with their ground-truth annotations to distinguish correctly identified background images from missed damage.

Visual inspection is preliminary and does not constitute a quantitative assessment of prediction correctness.

**Generated artifact directory:**

`RoadSight-evaluation/baseline_v1_predictions/`

## 9. Model Limitations

The initial evaluation identified several areas requiring improvement:

1. **Class imbalance:** Pothole annotations are less frequent than Longitudinal Crack annotations.
2. **Pothole detection:** Pothole has the weakest class-wise precision, recall and mAP.
3. **Localization:** The gap between mAP@50 and mAP@50–95 indicates weaker performance at stricter IoU thresholds.
4. **Missed detections:** Overall recall of 52.61% indicates that a substantial proportion of annotated objects are not detected.
5. **False positives:** Overall precision of 57.83% indicates that incorrect predictions remain a concern.
6. **Generalization:** Performance on the untouched test split has not yet been measured.

These limitations will guide subsequent model optimization.

## 10. Baseline Acceptance and Development Decision

The model is accepted as **RoadSight Baseline v1 for initial application integration**, not as a final production-ready detection model.

The current model provides a working inference baseline that can be integrated into the application while model improvements continue independently.

The application will include a human verification workflow so that inspectors can review, correct, add or reject detections.

The model does not predict physical damage severity. Severity assessment remains a manual responsibility of the reviewer.

### Future Optimization Objectives

The following are provisional engineering targets, not achieved results or guaranteed outcomes.

| Metric | Baseline v1 | Initial target |
|---|---:|---:|
| Precision | 57.83% | 70%+ |
| Recall | 52.61% | 70%+ |
| mAP@50 | 54.31% | 70%+ |
| mAP@50–95 | 28.65% | 40%+ |

Future experiments may investigate:

- Alternative YOLO model sizes.
- Higher input image resolutions.
- Dataset augmentation strategies.
- Class imbalance mitigation.
- Confidence threshold tuning.
- Bounding-box localization improvements.
- Per-class error analysis.

All future model versions should be evaluated against the same validation split to enable meaningful comparisons.

The untouched test split should be reserved for final evaluation after model development decisions are complete.

## 11. Evaluation Artifacts

The following files were generated during the baseline experiment:

| Artifact | Description |
|---|---|
| `best.pt` | Best-performing model checkpoint |
| `last.pt` | Final training checkpoint |
| `args.yaml` | Saved training configuration |
| `results.csv` | Training and validation metrics |
| `results.png` | Training metrics visualization |
| `confusion_matrix.png` | Confusion matrix |
| `confusion_matrix_normalized.png` | Normalized confusion matrix |
| `labels.jpg` | Dataset label visualization |

The final model checkpoint and evaluation outputs were saved under the Kaggle working directory and backed up.

**Conclusion:** RoadSight Baseline v1 establishes the initial performance benchmark for the road damage detection component. Application development can proceed using this checkpoint while model optimization and further evaluation remain part of the ongoing development process.