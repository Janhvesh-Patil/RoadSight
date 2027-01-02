package com.roadsight.user.repository;

import com.roadsight.user.entity.Role;
import com.roadsight.user.entity.User;
import jakarta.persistence.EntityManager;
import jakarta.persistence.PersistenceContext;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.boot.jdbc.test.autoconfigure.AutoConfigureTestDatabase;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;

import java.util.Optional;
import java.util.TimeZone;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;

@DataJpaTest
@Testcontainers
@ActiveProfiles("test")
@AutoConfigureTestDatabase(replace = AutoConfigureTestDatabase.Replace.NONE)
public class UserRepositoryTest {

    @Autowired
    private UserRepository userRepository;

    @PersistenceContext
    private EntityManager entityManager;

    static {
        System.setProperty("user.timezone", "Asia/Kolkata");

        TimeZone.setDefault(
                TimeZone.getTimeZone("Asia/Kolkata")
        );
    }

    @Container
    static final PostgreSQLContainer postgres = new PostgreSQLContainer("postgres:18.1")
            .withDatabaseName("roadsight_repository_test")
            .withUsername("test_user")
            .withPassword("test_password");

    @DynamicPropertySource
    static void configureDatabase(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", postgres::getJdbcUrl);
        registry.add("spring.datasource.username", postgres::getUsername);
        registry.add("spring.datasource.password", postgres::getPassword);
    }

    @Test
    public void shouldSaveAndFindUserByUsername() {

        //Arrange
        String username = "repo_" + UUID.randomUUID().toString().replace("-", "");

        User user = new User(
                username,
                username + "@roadsight.test",
                "encoded-test-password",
                Role.INSPECTOR
        );

        // Act
        User savedUser = userRepository.saveAndFlush(user);
        assertNotNull(savedUser.getUserId());
        entityManager.clear();
        Optional<User> foundUser = userRepository.findByUsername(username);

        // Assert
        assertTrue(foundUser.isPresent());

        User actualUser = foundUser.orElseThrow();

        assertEquals(savedUser.getUserId(), actualUser.getUserId());
        assertEquals(username, actualUser.getUsername());
        assertEquals(Role.INSPECTOR, actualUser.getRole());
        assertNotNull(actualUser.getCreatedAt());
    }

    @Test
    public void shouldFindUserByEmail() {
        //Arrange
        String username = "repo_" + UUID.randomUUID().toString().replace("-", "");
        String email = username + "@roadsight.test";

        User user = new User(
                username,
                email,
                "encoded-test-password",
                Role.INSPECTOR
        );

        // Act
        User savedUser = userRepository.saveAndFlush(user);
        assertNotNull(savedUser.getUserId());
        entityManager.clear();
        Optional<User> foundUser = userRepository.findByEmail(email);

        // Assert
        assertTrue(foundUser.isPresent());

        User actualUser = foundUser.orElseThrow();

        assertEquals(email, actualUser.getEmail());
        assertEquals(Role.INSPECTOR, actualUser.getRole());
        assertNotNull(actualUser.getCreatedAt());
    }

    @Test
    public void shouldReturnEmptyWhenUsernameDoesNotExist() {
        String username = "repo_" + UUID.randomUUID().toString().replace("-", "");

        Optional<User> foundUser = userRepository.findByUsername(username);

        assertFalse(foundUser.isPresent());
    }

    @Test
    public void shouldReturnEmptyWhenEmailDoesNotExist() {
        String email = "repo_" +
                UUID.randomUUID().toString().replace("-", "") +
                "@roadsight.test";

        Optional<User> foundUser = userRepository.findByEmail(email);

        assertTrue(foundUser.isEmpty());
    }

    @Test
    public void shouldReflectUsernameExistenceBeforeAndAfterSave() {
        String username = "repo_" + UUID.randomUUID().toString().replace("-", "");
        assertFalse(userRepository.existsByUsername(username));
        User user = new User(
                username,
                username + "@roadsight.test",
                "encoded-test-password",
                Role.INSPECTOR
        );
        userRepository.saveAndFlush(user);
        assertTrue(userRepository.existsByUsername(username));
    }

    @Test
    public void shouldReflectEmailExistenceBeforeAndAfterSave() {
        String username = "repo_" + UUID.randomUUID().toString().replace("-", "");
        String email = username + "@roadsight.test";
        assertFalse(userRepository.existsByEmail(email));
        User user = new User(
                username,
                email,
                "encoded-test-password",
                Role.INSPECTOR
        );
        userRepository.saveAndFlush(user);
        assertTrue(userRepository.existsByEmail(email));
    }
}
