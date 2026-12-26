package com.roadsight;

import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import org.testcontainers.postgresql.PostgreSQLContainer;

import java.util.TimeZone;

@SpringBootTest
@Testcontainers
@ActiveProfiles("test")
class RoadsightBackendApplicationTests {

	static {
		System.setProperty("user.timezone", "Asia/Kolkata");
		TimeZone.setDefault(
				TimeZone.getTimeZone("Asia/Kolkata")
		);
	}

	@Container
	static final PostgreSQLContainer postgres =
			new PostgreSQLContainer("postgres:18.1")
					.withDatabaseName("roadsight_application_test")
					.withUsername("test_user")
					.withPassword("test_password");

	@DynamicPropertySource
	static void configureDatabase(DynamicPropertyRegistry registry) {
		registry.add("spring.datasource.url", postgres::getJdbcUrl);
		registry.add("spring.datasource.username", postgres::getUsername);
		registry.add("spring.datasource.password", postgres::getPassword);
	}

	@Test
	void contextLoads() {
	}

}
