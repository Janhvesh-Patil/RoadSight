# RoadSight — Project Charter

**Project:** RoadSight — Road Damage Intelligence and Maintenance Management Platform  
**Version:** 1.0  
**Status:** Initial Draft

## 1. Problem Statement

Road damage identification and maintenance reporting can involve manual inspections, fragmented reporting processes, and limited visibility into the status of reported issues.

RoadSight aims to streamline this workflow by combining computer vision-based road damage detection with human verification and structured maintenance management.

## 2. Project Objectives

- Detect and classify road damage from uploaded images.
- Localize detected damage using bounding boxes.
- Allow authorized users to verify, reject, and correct model predictions.
- Support manual severity assessment and transparent maintenance prioritization.
- Track maintenance issues through their lifecycle.
- Provide analytical insights and CSV reports.

## 3. Supported Damage Categories

The initial ML model will identify five categories:

1. Longitudinal Crack
2. Transverse Crack
3. Alligator Crack
4. Other Corruption
5. Pothole

The model will output predicted classes, bounding boxes, and confidence scores.

**Note:** The model will not predict physical damage severity. Severity assessment will initially be performed by human reviewers.

## 4. User Roles

| Role | Responsibilities |
|---|---|
| Field Inspector | Upload road images and inspection details. |
| Reviewer | Verify, reject, or correct model predictions and assess severity. |
| Maintenance Coordinator | Prioritize maintenance issues and track repair progress. |
| Administrator | Manage users, roles, and system activity. |

## 5. Technology Stack

| Component | Technology |
|---|---|
| Main Backend | Java, Spring Boot |
| ML Inference Service | Python, FastAPI |
| Object Detection | YOLOv8 |
| Computer Vision | OpenCV |
| Database | PostgreSQL |
| ORM | Spring Data JPA / Hibernate |
| Frontend | HTML, CSS, JavaScript |
| API Communication | REST, JSON |
| ML Training | Google Colab |
| Version Control | Git, GitHub |

## 6. Functional Requirements

- User authentication and role-based access control.
- Road image upload and inspection creation.
- Automated road damage detection.
- Storage and retrieval of model predictions.
- Human verification and correction of predictions.
- Manual severity assessment.
- Maintenance issue prioritization and status tracking.
- Analytics and CSV report generation.

## 7. Non-Functional Requirements

- **Reliability:** Handle inference failures and provide appropriate error responses.
- **Maintainability:** Keep application modules and responsibilities clearly separated.
- **Security:** Enforce authentication, authorization, and input validation.
- **Scalability:** Design asynchronous processing to accommodate larger inspection workloads.
- **Testability:** Include unit, integration, and API-level tests.
- **Traceability:** Maintain an audit history of important user actions and prediction corrections.

## 8. Scope Boundaries

### Included in Initial Scope

- Five-class road damage detection.
- Human-in-the-loop prediction verification.
- Inspection and maintenance workflows.
- Role-based access control.
- Analytics and CSV reporting.

### Deferred or Excluded

- GPS-based mapping and geographical visualization.
- Dedicated mobile application.
- Real-time vehicle camera integration.
- Automated physical severity prediction.
- Chatbot functionality.
- Kafka, Kubernetes, and distributed microservices architecture.

## 9. High-Level Architecture

RoadSight will use a Spring Boot modular monolith as its primary application backend.

The Python FastAPI service will handle ML inference and communicate with Spring Boot through REST APIs.

PostgreSQL will store application data, while uploaded images will be stored separately from the relational database.

## 10. Success Criteria

The project will be considered functionally successful when:

- The ML pipeline produces reproducible evaluation results on the supplied dataset.
- The backend can manage inspections and persist inference results.
- Users can verify and correct predictions.
- Maintenance issues can be prioritized and tracked.
- The application provides reliable APIs, meaningful tests, and usable documentation.

Quantitative ML performance targets and application performance benchmarks will be established after baseline evaluation and system testing.

---

**Document Status:** Initial project scope. Requirements may evolve through documented engineering decisions.