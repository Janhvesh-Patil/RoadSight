# RoadSight — Database Design

## 1. Overview

RoadSight uses PostgreSQL as its relational database.

The database stores user accounts, inspections, uploaded image metadata, ML inference results, individual damage detections, human reviews, and maintenance requests.

The design follows a relational model with primary keys, foreign keys, unique constraints, and controlled status values.

### Initial Design Decisions

- One image per inspection.
- One predefined role per user.
- Maintenance requests are created manually by a Maintenance Coordinator.
- One completed inspection review per inspection.
- An inspection may generate zero or one maintenance request.
- Original ML predictions are preserved independently of human corrections.
- Image files are stored outside PostgreSQL; the database stores their storage references and metadata.
- The application follows a modular monolithic architecture using Spring Boot, with a separate Python FastAPI inference service.

---

## 2. Entities and Attributes

### 2.1 User

Stores application user and account information.

| Attribute | Description |
|---|---|
| user_id (PK) | Unique identifier |
| username | Unique username |
| email | Unique email |
| password_hash | Hashed password |
| phone_number | Contact number |
| role | User role |
| is_active | Account enabled/disabled |
| created_at | Account creation timestamp |

**Available roles:**
- INSPECTOR
- REVIEWER
- COORDINATOR
- ADMIN

The role is represented as a Java enum and persisted as a string.

### 2.2 Inspection

Represents an inspection submitted by a field inspector.

| Attribute | Description |
|---|---|
| inspection_id (PK) | Unique identifier |
| inspector_id (FK) | References User |
| status | Inspection workflow status |
| description | Optional inspection notes |
| latitude | Optional GPS latitude |
| longitude | Optional GPS longitude |
| created_at | Submission timestamp |
| updated_at | Last update timestamp |

Each inspection belongs to exactly one inspector.

### 2.3 Image

Stores uploaded image metadata and its storage reference.

| Attribute | Description |
|---|---|
| image_id (PK) | Unique identifier |
| inspection_id (FK, UNIQUE) | References Inspection |
| storage_path | Image storage location |
| original_filename | Original filename |
| content_type | JPEG, PNG, WebP |
| file_size | File size in bytes |
| width | Image width |
| height | Image height |
| uploaded_at | Upload timestamp |

The unique constraint on inspection_id ensures that an inspection cannot have multiple images.

The actual image file is stored separately from the relational database.

### 2.4 InferenceResult

Represents one execution of the ML inference service.

| Attribute | Description |
|---|---|
| inference_id (PK) | Unique identifier |
| image_id (FK) | References Image |
| model_version | Model checkpoint version |
| detection_count | Number of detected objects |
| processing_status | Inference processing outcome |
| processed_at | Processing completion timestamp |

An image can have multiple inference results if it is processed again using a different model version or after a previous processing attempt.

### 2.5 Detection

Represents an individual road damage prediction returned by YOLOv8.

| Attribute | Description |
|---|---|
| detection_id (PK) | Unique identifier |
| inference_id (FK) | References InferenceResult |
| class_id | YOLO class identifier |
| class_name | Predicted damage category |
| confidence | Model confidence score |
| x1, y1 | Top-left bounding-box coordinates |
| x2, y2 | Bottom-right bounding-box coordinates |

One inference result can produce zero, one, or multiple detections.

Bounding-box coordinates are expressed in pixels relative to the original image.

### 2.6 InspectionReview

Represents the human review of an inspection.

| Attribute | Description |
|---|---|
| review_id (PK) | Unique identifier |
| inspection_id (FK, UNIQUE) | References Inspection |
| reviewer_id (FK) | References User |
| review_status | ACCEPTED, CORRECTED, REJECTED |
| severity | LOW, MEDIUM, HIGH, CRITICAL |
| comments | Reviewer comments |
| reviewed_at | Review timestamp |

Severity is manually assessed by the reviewer. It is not predicted by the YOLO model.

For the initial implementation, an inspection can have at most one completed review.

### 2.7 MaintenanceRequest

Represents a road repair requirement created manually by a Maintenance Coordinator.

| Attribute | Description |
|---|---|
| request_id (PK) | Unique identifier |
| inspection_id (FK, UNIQUE) | References Inspection |
| created_by (FK) | Coordinator who created the request |
| assigned_to (FK, nullable) | User responsible for repair |
| priority | LOW, MEDIUM, HIGH, CRITICAL |
| status | Maintenance workflow status |
| created_at | Request creation timestamp |
| due_date | Optional target completion date |
| completed_at | Completion timestamp |

An inspection may have no maintenance request or one maintenance request.

A coordinator decides whether an inspection requires maintenance after reviewing its results.

**Priority and severity are different:**
- Severity describes the assessed condition of road damage.
- Priority determines how urgently the repair should be handled.

---

## 3. Entity Relationships

| Relationship | Cardinality | Explanation |
|---|---|---|
| User → Inspection | 1:N | An inspector can submit multiple inspections |
| Inspection → Image | 1:1 | One image per inspection |
| Image → InferenceResult | 1:N | An image can have multiple inference executions |
| InferenceResult → Detection | 1:N | An inference can produce multiple detections |
| Inspection → InspectionReview | 1:0..1 | An inspection may have one completed review |
| User → InspectionReview | 1:N | A reviewer can review multiple inspections |
| Inspection → MaintenanceRequest | 1:0..1 | An inspection may generate one maintenance request |
| User → MaintenanceRequest (created_by) | 1:N | A coordinator can create multiple requests |
| User → MaintenanceRequest (assigned_to) | 0..1:N | A user may be assigned multiple requests; assignment is optional |

---

## 4. Entity Relationship Diagrams

The ER diagrams below represent the initial database design.

### 4.1 Core Inspection and Inference Workflow

```mermaid
erDiagram
    USER ||--o{ INSPECTION : submits
    INSPECTION ||--|| IMAGE : contains
    IMAGE ||--o{ INFERENCE_RESULT : processed_by
    INFERENCE_RESULT ||--o{ DETECTION : produces

    USER {
        BIGINT user_id PK
        VARCHAR username UK
        VARCHAR email UK
        VARCHAR password_hash
        VARCHAR phone_number
        VARCHAR role
        BOOLEAN is_active
        TIMESTAMP created_at
    }

    INSPECTION {
        BIGINT inspection_id PK
        BIGINT inspector_id FK
        VARCHAR status
        TEXT description
        DECIMAL latitude
        DECIMAL longitude
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }

    IMAGE {
        BIGINT image_id PK
        BIGINT inspection_id FK,UK
        VARCHAR storage_path
        VARCHAR original_filename
        VARCHAR content_type
        BIGINT file_size
        INT width
        INT height
        TIMESTAMP uploaded_at
    }

    INFERENCE_RESULT {
        BIGINT inference_id PK
        BIGINT image_id FK
        VARCHAR model_version
        INT detection_count
        VARCHAR processing_status
        TIMESTAMP processed_at
    }

    DETECTION {
        BIGINT detection_id PK
        BIGINT inference_id FK
        INT class_id
        VARCHAR class_name
        DECIMAL confidence
        DECIMAL x1
        DECIMAL y1
        DECIMAL x2
        DECIMAL y2
    }
```

### 4.2 Human Review and Maintenance Workflow

```mermaid
erDiagram
    INSPECTION ||--o| INSPECTION_REVIEW : receives
    USER ||--o{ INSPECTION_REVIEW : performs

    INSPECTION ||--o| MAINTENANCE_REQUEST : generates
    USER ||--o{ MAINTENANCE_REQUEST : creates
    USER o|--o{ MAINTENANCE_REQUEST : assigned_to

    INSPECTION_REVIEW {
        BIGINT review_id PK
        BIGINT inspection_id FK,UK
        BIGINT reviewer_id FK
        VARCHAR review_status
        VARCHAR severity
        TEXT comments
        TIMESTAMP reviewed_at
    }

    MAINTENANCE_REQUEST {
        BIGINT request_id PK
        BIGINT inspection_id FK,UK
        BIGINT created_by FK
        BIGINT assigned_to FK
        VARCHAR priority
        VARCHAR status
        TIMESTAMP created_at
        TIMESTAMP due_date
        TIMESTAMP completed_at
    }
```

### 4.3 ER Diagram Notation

| Symbol | Meaning |
|---|---|
| PK | Primary Key |
| FK | Foreign Key |
| UK | Unique Key |
| `||` | Exactly one |
| `o|` | Zero or one |
| `o{` | Zero or many |
| `|{` | One or many |

The diagrams represent logical relationships. Actual PostgreSQL column types, nullability, indexes, and constraints will be finalized during implementation.

---

## 5. Workflow Statuses

### 5.1 Inspection Status

Proposed initial lifecycle:

| Status | Description |
|---|---|
| SUBMITTED | Inspector has submitted the inspection |
| PROCESSING | ML inference is being performed |
| REVIEW_PENDING | Predictions are available for human review |
| REVIEWED | Inspection has been reviewed |
| CLOSED | Inspection workflow has concluded |
| REJECTED | Inspection has been rejected |

These statuses will be represented using a Java enum.

Allowed state transitions will be enforced through service-layer business rules.

### 5.2 Inference Processing Status

Proposed values:

- PENDING
- PROCESSING
- COMPLETED
- FAILED

A failed inference can be retried without creating a false successful result.

### 5.3 Inspection Review Status

Proposed values:

- ACCEPTED
- CORRECTED
- REJECTED

These indicate the outcome of human verification.

### 5.4 Maintenance Request Status

Proposed values:

- PENDING
- ASSIGNED
- IN_PROGRESS
- COMPLETED
- CANCELLED

Maintenance requests have an independent lifecycle from inspections.

---

## 6. Maintenance Queue

The maintenance queue is implemented using the MaintenanceRequest table.

No separate Queue table or messaging infrastructure is required for the initial implementation.

Requests can be retrieved from PostgreSQL using priority and creation timestamp ordering.

**Proposed ordering:**

1. CRITICAL
2. HIGH
3. MEDIUM
4. LOW

Within the same priority, older requests are handled first.

Completed and cancelled requests can be excluded from the active queue.

Priority is assigned as part of maintenance request creation or updated through authorized workflow operations.

---

## 7. Human Verification and Model Improvement

Original YOLO predictions must remain unchanged after human review.

Human corrections should be recorded separately so that they can be used as verified annotations for future model improvement.

### 7.1 Planned Extension: DetectionReview

This entity is proposed for a later implementation phase and is not part of the initial database schema.

| Attribute | Description |
|---|---|
| detection_review_id (PK) | Unique identifier |
| detection_id (FK) | Original model detection |
| review_id (FK) | Associated inspection review |
| decision | ACCEPTED, CORRECTED, REJECTED |
| corrected_class_id | Nullable corrected class |
| corrected bounding-box coordinates | Optional corrected coordinates |
| comments | Optional reviewer comments |

A future annotation workflow should also support manually adding detections that the model missed.

This is important because correcting existing detections alone cannot capture false negatives.

### 7.2 Model-Improvement Workflow

1. The ML service generates predictions.
2. A reviewer accepts, corrects, or rejects predictions.
3. Human-verified annotations are preserved.
4. Verified annotations are exported into a curated dataset.
5. The dataset can be used for offline model retraining.
6. The new model is evaluated against the existing baseline.
7. A new model version is deployed only after successful evaluation.

Human corrections are training-data candidates, not automatic model updates.

Spring Boot manages and stores the review information. Model retraining and evaluation remain part of the Python ML workflow.

---

## 8. Database Constraints and Business Rules

The following rules must be enforced through database constraints and application-level validation wherever appropriate:

1. Usernames and email addresses must be unique.
2. Every inspection must reference a valid inspector.
3. An inspection must have exactly one image before it can enter processing.
4. An image can have multiple inference results.
5. A detection must reference a valid inference result.
6. An inspection can have at most one completed review.
7. Only authorized reviewers can complete inspection reviews.
8. A maintenance request can only be created after an inspection has been reviewed and accepted as requiring maintenance.
9. A maintenance request must reference the coordinator who created it.
10. A completed maintenance request must have a completion timestamp.
11. A user account must have exactly one predefined role.
12. Original model predictions must not be overwritten by human corrections.

Some of these are workflow rules and therefore belong in the service layer rather than relying exclusively on database constraints.

---

## 9. Storage Strategy

PostgreSQL stores relational information and metadata.

Uploaded image files are stored separately in the configured file storage location.

The Image entity stores the storage path and associated metadata rather than the image's binary contents.

This separation avoids unnecessarily storing large image files inside the relational database.

---

## 10. Spring Boot Persistence Architecture

RoadSight uses Spring Data JPA and Hibernate for database persistence.

The persistence flow is:

**Controller → Service → Repository → Database**

| Component | Responsibility |
|---|---|
| Controller | Handles HTTP requests and responses |
| Service | Implements business logic and coordinates operations |
| Repository | Provides database access using Spring Data JPA |
| Entity | Represents persisted database records |
| DTO | Defines API request and response structures |

Spring Data JPA repositories provide the DAO (Data Access Object) abstraction.

A separate generic DAO layer will not be introduced because it would duplicate repository functionality.

Custom repository implementations can be added when complex database operations require them.

---

## 11. Initial Implementation Scope

The initial database implementation includes:

1. User
2. Inspection
3. Image
4. InferenceResult
5. Detection
6. InspectionReview
7. MaintenanceRequest

DetectionReview and the complete model-improvement feedback workflow are planned extensions.

The database design can be extended as the application evolves without introducing Kafka, Kubernetes, or a microservices architecture.

