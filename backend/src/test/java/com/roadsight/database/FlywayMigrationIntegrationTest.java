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
import java.util.HashSet;
import java.util.Set;
import java.util.TimeZone;

import static org.junit.jupiter.api.Assertions.assertEquals;

@Testcontainers
class FlywayMigrationIntegrationTest {

    static {
        System.setProperty("user.timezone", "Asia/Kolkata");

        TimeZone.setDefault(
                TimeZone.getTimeZone("Asia/Kolkata")
        );

        System.out.println("Test JVM timezone: " + TimeZone.getDefault().getID());
    }

    @Container
    static final PostgreSQLContainer postgres =
            new PostgreSQLContainer("postgres:18.1")
                    .withDatabaseName("roadsight_test")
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
    void shouldApplyAllSevenMigrations() throws SQLException {

        String sql = """
                SELECT COUNT(*)
                FROM flyway_schema_history
                WHERE success = TRUE
                  AND version IS NOT NULL
                """;

        try (Connection connection = getConnection();
             PreparedStatement statement =
                     connection.prepareStatement(sql);
             ResultSet resultSet = statement.executeQuery()) {

            resultSet.next();

            assertEquals(7, resultSet.getInt(1));
        }
    }

    @Test
    void shouldCreateAllExpectedTables() throws SQLException {

        Set<String> expectedTables = Set.of(
                "users",
                "inspections",
                "images",
                "inference_results",
                "detections",
                "inspection_reviews",
                "maintenance_requests"
        );

        Set<String> actualTables = new HashSet<>();

        String sql = """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                  AND table_type = 'BASE TABLE'
                  AND table_name <> 'flyway_schema_history'
                """;

        try (Connection connection = getConnection();
             PreparedStatement statement =
                     connection.prepareStatement(sql);
             ResultSet resultSet = statement.executeQuery()) {

            while (resultSet.next()) {
                actualTables.add(resultSet.getString("table_name"));
            }
        }

        assertEquals(expectedTables, actualTables);
    }

    private static Connection getConnection() throws SQLException {
        return DriverManager.getConnection(
                postgres.getJdbcUrl(),
                postgres.getUsername(),
                postgres.getPassword()
        );
    }
}
