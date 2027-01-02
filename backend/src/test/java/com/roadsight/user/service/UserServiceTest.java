package com.roadsight.user.service;

import com.roadsight.user.dto.RegisterUserRequest;
import com.roadsight.user.dto.UserResponse;
import com.roadsight.user.entity.Role;
import com.roadsight.user.entity.User;
import com.roadsight.user.exceptions.UserAlreadyExistsException;
import com.roadsight.user.repository.UserRepository;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;

import org.mockito.ArgumentCaptor;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.Mockito;
import org.mockito.junit.jupiter.MockitoExtension;

import org.springframework.security.crypto.password.PasswordEncoder;

import static org.junit.jupiter.api.Assertions.*;

@ExtendWith(MockitoExtension.class)
public class UserServiceTest {

    @Mock
    private UserRepository userRepository;

    @Mock
    private PasswordEncoder passwordEncoder;

    @InjectMocks
    private UserService userService;

    @Test
    public void shouldRegisterUserSuccessfully() {
        // Arrange
        RegisterUserRequest request = new RegisterUserRequest(
                "testuser",
                "testemail@roadsight.com",
                "password",
                "1234567890"
        );

        Mockito.when(userRepository.existsByUsername("testuser"))
                .thenReturn(false);

        Mockito.when(userRepository.existsByEmail("testemail@roadsight.com"))
                .thenReturn(false);

        Mockito.when(passwordEncoder.encode("password"))
                .thenReturn("mockPassword123");

        Mockito.when(userRepository.save(Mockito.any(User.class)))
                .thenAnswer(invocation -> invocation.getArgument(0));

        // Act
        UserResponse response = userService.register(request);

        // Assert: Response
        assertEquals("testuser", response.username());
        assertEquals("testemail@roadsight.com", response.email());
        assertEquals(Role.INSPECTOR, response.role());
        assertEquals("1234567890", response.phoneNumber());

        // Assert: Password encoding
        Mockito.verify(passwordEncoder).encode("password");

        // Assert: Persisted entity
        ArgumentCaptor<User> userCaptor =
                ArgumentCaptor.forClass(User.class);

        Mockito.verify(userRepository).save(userCaptor.capture());

        User capturedUser = userCaptor.getValue();

        assertEquals("mockPassword123", capturedUser.getPasswordHash());
        assertEquals("testuser", capturedUser.getUsername());
        assertEquals("testemail@roadsight.com", capturedUser.getEmail());
        assertEquals(Role.INSPECTOR, capturedUser.getRole());
    }

    @Test
    public void shouldThrowExceptionWhenUsernameExists() {
        // Arrange
        RegisterUserRequest request = new RegisterUserRequest(
                "existinguser",
                "newemail@roadsight.com",
                "password",
                null
        );

        Mockito.when(userRepository.existsByUsername("existinguser"))
                .thenReturn(true);

        // Act
        UserAlreadyExistsException exception = assertThrows(
                UserAlreadyExistsException.class,
                () -> userService.register(request)
        );

        // Assert
        assertEquals("Username already exists", exception.getMessage());

        Mockito.verify(userRepository, Mockito.never()).existsByEmail(Mockito.anyString());
        Mockito.verify(userRepository, Mockito.never()).save(Mockito.any(User.class));
        Mockito.verifyNoInteractions(passwordEncoder);
    }

    @Test
    public void shouldThrowExceptionWhenEmailExists() {
        // Arrange
        RegisterUserRequest request = new RegisterUserRequest(
                "newuser",
                "existingemail@roadsight.com",
                "password",
                null
        );

        Mockito.when(userRepository.existsByUsername("newuser"))
                .thenReturn(false);

        Mockito.when(userRepository.existsByEmail("existingemail@roadsight.com"))
                .thenReturn(true);

        // Act
        UserAlreadyExistsException exception = assertThrows(
                UserAlreadyExistsException.class,
                () -> userService.register(request)
        );

        // Assert
        assertEquals("Email address already exists", exception.getMessage());

        Mockito.verify(passwordEncoder, Mockito.never()).encode(Mockito.anyString());
        Mockito.verify(userRepository, Mockito.never()).save(Mockito.any(User.class));
    }

    @Test
    public void shouldRegisterUserWithoutPhoneNumber() {
        // Arrange
        RegisterUserRequest request = new RegisterUserRequest(
                "testuser",
                "testemail@roadsight.com",
                "password",
                null
        );

        Mockito.when(userRepository.existsByUsername("testuser"))
                .thenReturn(false);

        Mockito.when(userRepository.existsByEmail("testemail@roadsight.com"))
                .thenReturn(false);

        Mockito.when(passwordEncoder.encode("password"))
                .thenReturn("mockPassword123");

        Mockito.when(userRepository.save(Mockito.any(User.class)))
                .thenAnswer(invocation -> invocation.getArgument(0));

        // Act
        UserResponse response = userService.register(request);

        // Assert
        assertNull(response.phoneNumber());

        ArgumentCaptor<User> userCaptor =
                ArgumentCaptor.forClass(User.class);

        Mockito.verify(userRepository).save(userCaptor.capture());

        assertNull(userCaptor.getValue().getPhoneNumber());
    }
}
