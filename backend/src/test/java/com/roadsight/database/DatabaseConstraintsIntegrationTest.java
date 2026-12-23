package com.roadsight.database;

import org.flywaydb.core.Flyway;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import org.testcontainers.postgresql.PostgreSQLContainer;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.TimeZone;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

@Testcontainers
class DatabaseConstraintsIntegrationTest {

    static {
        System.setProperty("user.timezone", "Asia/Kolkata");

        TimeZone.setDefault(
                TimeZone.getTimeZone("Asia/Kolkata")
        );
    }

    @Container
    static final PostgreSQLContainer postgres =
            new PostgreSQLContainer("postgres:18.1")
                    .withDatabaseName("roadsight_constraints_test")
                    .withUsername("test_user")
                    .withPassword("test_password");

    @BeforeAll
    static void migrateDatabase() {
        Flyway.configure()
                .dataSource(
                        postgres.getJdbcUrl(),
                        postgres.getUsername(),
                        postgres.getPassword()
                )
                .locations("classpath:db/migration")
                .load()
                .migrate();
    }

    @Test
    void shouldRejectDuplicateUsername() throws SQLException {
        String suffix = UUID.randomUUID().toString().replace("-", "");
        String username = "duplicate_user_" + suffix;

        insertUser(
                username,
                "first_" + suffix + "@roadsight.test",
                "INSPECTOR"
        );

        expectSqlState(
                "23505",
                """
                INSERT INTO users (username, email, password_hash, role)
                VALUES (?, ?, ?, ?)
                """,
                username,
                "second_" + suffix + "@roadsight.test",
                "test-hash",
                "INSPECTOR"
        );
    }

    @Test
    void shouldRejectUnsupportedUserRole() throws SQLException {
        String suffix = UUID.randomUUID().toString().replace("-", "");

        expectSqlState(
                "23514",
                """
                INSERT INTO users (username, email, password_hash, role)
                VALUES (?, ?, ?, ?)
                """,
                "invalid_role_" + suffix,
                "invalid_" + suffix + "@roadsight.test",
                "test-hash",
                "SUPERUSER"
        );
    }

    @Test
    void shouldRejectInspectionWithNonexistentInspector()
            throws SQLException {

        expectSqlState(
                "23503",
                """
                INSERT INTO inspections (inspector_id)
                VALUES (?)
                """,
                Long.MAX_VALUE
        );
    }

    @Test
    void shouldRejectInspectionWithIncompleteGpsCoordinates()
            throws SQLException {

        long inspectorId = insertUser("INSPECTOR");

        expectSqlState(
                "23514",
                """
                INSERT INTO inspections (inspector_id, latitude)
                VALUES (?, ?)
                """,
                inspectorId,
                18.5204
        );
    }

    @Test
    void shouldRejectMultipleImagesForSameInspection()
            throws SQLException {

        long inspectorId = insertUser("INSPECTOR");
        long inspectionId = insertInspection(inspectorId);

        insertImage(inspectionId);

        expectSqlState(
                "23505",
                """
                INSERT INTO images (
                    inspection_id,
                    storage_path,
                    original_filename,
                    content_type,
                    file_size
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                inspectionId,
                "test/duplicate-image.jpg",
                "duplicate-image.jpg",
                "image/jpeg",
                2048L
        );
    }

    @Test
    void shouldRejectCompletedInferenceWithoutProcessedAt()
            throws SQLException {

        long inspectorId = insertUser("INSPECTOR");
        long inspectionId = insertInspection(inspectorId);
        long imageId = insertImage(inspectionId);

        expectSqlState(
                "23514",
                """
                INSERT INTO inference_results (
                    image_id,
                    model_version,
                    processing_status
                )
                VALUES (?, ?, ?)
                """,
                imageId,
                "test-model-v1",
                "COMPLETED"
        );
    }

    @Test
    void shouldRejectDetectionWithConfidenceAboveOne()
            throws SQLException {

        long inspectorId = insertUser("INSPECTOR");
        long inspectionId = insertInspection(inspectorId);
        long imageId = insertImage(inspectionId);
        long inferenceId = insertInferenceResult(imageId);

        expectSqlState(
                "23514",
                """
                INSERT INTO detections (
                    inference_id,
                    class_id,
                    class_name,
                    confidence,
                    x1,
                    y1,
                    x2,
                    y2
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                inferenceId,
                0,
                "Longitudinal Crack",
                1.2,
                0.0,
                0.0,
                10.0,
                10.0
        );
    }

    @Test
    void shouldRejectMultipleReviewsForSameInspection()
            throws SQLException {

        long inspectorId = insertUser("INSPECTOR");
        long reviewerId = insertUser("REVIEWER");
        long inspectionId = insertInspection(inspectorId);

        insertReview(inspectionId, reviewerId);

        expectSqlState(
                "23505",
                """
                INSERT INTO inspection_reviews (
                    inspection_id,
                    reviewer_id,
                    review_status,
                    severity
                )
                VALUES (?, ?, ?, ?)
                """,
                inspectionId,
                reviewerId,
                "ACCEPTED",
                "HIGH"
        );
    }

    @Test
    void shouldRejectCompletedMaintenanceWithoutCompletionTimestamp()
            throws SQLException {

        long inspectorId = insertUser("INSPECTOR");
        long reviewerId = insertUser("REVIEWER");
        long coordinatorId = insertUser("COORDINATOR");

        long inspectionId = insertInspection(inspectorId);

        // A valid accepted review precedes the maintenance request.
        insertReview(inspectionId, reviewerId);

        expectSqlState(
                "23514",
                """
                INSERT INTO maintenance_requests (
                    inspection_id,
                    created_by,
                    priority,
                    status
                )
                VALUES (?, ?, ?, ?)
                """,
                inspectionId,
                coordinatorId,
                "HIGH",
                "COMPLETED"
        );
    }

    // --------------------------------------------------
    // Test data helpers
    // --------------------------------------------------

    private static long insertUser(String role) throws SQLException {
        String suffix = UUID.randomUUID().toString().replace("-", "");

        return insertUser(
                "test_user_" + suffix,
                "test_" + suffix + "@roadsight.test",
                role
        );
    }

    private static long insertUser(
            String username,
            String email,
            String role
    ) throws SQLException {

        String sql = """
                INSERT INTO users (username, email, password_hash, role)
                VALUES (?, ?, ?, ?)
                RETURNING user_id
                """;

        try (Connection connection = getConnection();
             PreparedStatement statement =
                     connection.prepareStatement(sql)) {

            statement.setString(1, username);
            statement.setString(2, email);
            statement.setString(3, "test-password-hash");
            statement.setString(4, role);

            try (ResultSet resultSet = statement.executeQuery()) {
                resultSet.next();
                return resultSet.getLong("user_id");
            }
        }
    }

    private static long insertInspection(long inspectorId)
            throws SQLException {

        String sql = """
                INSERT INTO inspections (inspector_id)
                VALUES (?)
                RETURNING inspection_id
                """;

        try (Connection connection = getConnection();
             PreparedStatement statement =
                     connection.prepareStatement(sql)) {

            statement.setLong(1, inspectorId);

            try (ResultSet resultSet = statement.executeQuery()) {
                resultSet.next();
                return resultSet.getLong("inspection_id");
            }
        }
    }

    private static long insertImage(long inspectionId)
            throws SQLException {

        String suffix = UUID.randomUUID().toString().replace("-", "");

        String sql = """
                INSERT INTO images (
                    inspection_id,
                    storage_path,
                    original_filename,
                    content_type,
                    file_size
                )
                VALUES (?, ?, ?, ?, ?)
                RETURNING image_id
                """;

        try (Connection connection = getConnection();
             PreparedStatement statement =
                     connection.prepareStatement(sql)) {

            statement.setLong(1, inspectionId);
            statement.setString(2, "test/" + suffix + ".jpg");
            statement.setString(3, suffix + ".jpg");
            statement.setString(4, "image/jpeg");
            statement.setLong(5, 2048L);

            try (ResultSet resultSet = statement.executeQuery()) {
                resultSet.next();
                return resultSet.getLong("image_id");
            }
        }
    }

    private static long insertInferenceResult(long imageId)
            throws SQLException {

        String sql = """
                INSERT INTO inference_results (image_id, model_version)
                VALUES (?, ?)
                RETURNING inference_id
                """;

        try (Connection connection = getConnection();
             PreparedStatement statement =
                     connection.prepareStatement(sql)) {

            statement.setLong(1, imageId);
            statement.setString(2, "test-model-v1");

            try (ResultSet resultSet = statement.executeQuery()) {
                resultSet.next();
                return resultSet.getLong("inference_id");
            }
        }
    }

    private static void insertReview(
            long inspectionId,
            long reviewerId
    ) throws SQLException {

        String sql = """
                INSERT INTO inspection_reviews (
                    inspection_id,
                    reviewer_id,
                    review_status,
                    severity
                )
                VALUES (?, ?, ?, ?)
                """;

        try (Connection connection = getConnection();
             PreparedStatement statement =
                     connection.prepareStatement(sql)) {

            statement.setLong(1, inspectionId);
            statement.setLong(2, reviewerId);
            statement.setString(3, "ACCEPTED");
            statement.setString(4, "HIGH");

            statement.executeUpdate();
        }
    }

    // --------------------------------------------------
    // Assertion and connection helpers
    // --------------------------------------------------

    private static void expectSqlState(
            String expectedSqlState,
            String sql,
            Object... parameters
    ) throws SQLException {

        try (Connection connection = getConnection();
             PreparedStatement statement =
                     connection.prepareStatement(sql)) {

            for (int i = 0; i < parameters.length; i++) {
                statement.setObject(i + 1, parameters[i]);
            }

            SQLException exception = assertThrows(
                    SQLException.class,
                    statement::executeUpdate
            );

            assertEquals(
                    expectedSqlState,
                    exception.getSQLState(),
                    exception.getMessage()
            );
        }
    }

    private static Connection getConnection() throws SQLException {
        return DriverManager.getConnection(
                postgres.getJdbcUrl(),
                postgres.getUsername(),
                postgres.getPassword()
        );
    }
}