package com.roadsight.common;

import com.roadsight.user.dto.RegisterUserRequest;
import com.roadsight.user.exceptions.UserAlreadyExistsException;

import jakarta.servlet.http.HttpServletRequest;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;

import org.mockito.Mock;
import org.mockito.Mockito;
import org.mockito.junit.jupiter.MockitoExtension;

import org.springframework.core.MethodParameter;
import org.springframework.http.HttpStatus;
import org.springframework.validation.MapBindingResult;
import org.springframework.web.bind.MethodArgumentNotValidException;

import java.util.HashMap;

import static org.junit.jupiter.api.Assertions.*;

@ExtendWith(MockitoExtension.class)
public class GlobalExceptionHandlerTest {

    private final GlobalExceptionHandler handler =
            new GlobalExceptionHandler();

    private final Exception exception =
            new Exception("Internal Server Error");

    @Mock
    private HttpServletRequest request;

    @BeforeEach
    public void setUp() {
        Mockito.when(request.getRequestURI())
                .thenReturn("/api/test");
    }

    @Test
    public void shouldReturnInternalServerError() {
        var response = handler.handleUnexpectedException(exception, request);

        assertEquals(HttpStatus.INTERNAL_SERVER_ERROR, response.getStatusCode());
    }

    @Test
    public void shouldReturnExpectedErrorResponse() {
        var responseBody = handler
                .handleUnexpectedException(exception, request)
                .getBody();

        assertNotNull(responseBody);
        assertNotNull(responseBody.timestamp());
        assertEquals(500, responseBody.status());
        assertEquals("Internal Server Error", responseBody.error());
        assertEquals(
                "An unexpected error occurred. Please try again later.",
                responseBody.message()
        );
    }

    @Test
    public void shouldIncludeRequestUri() {
        var response = handler.handleUnexpectedException(exception, request);
        var body = response.getBody();

        assertNotNull(body);
        assertEquals("/api/test", body.path());
    }

    @Test
    public void shouldReturnConflictWhenUserAlreadyExists() {
        // Arrange
        UserAlreadyExistsException duplicateException =
                new UserAlreadyExistsException("Email address already exists");

        // Act
        var response = handler.handleUserAlreadyExists(
                duplicateException,
                request
        );

        // Assert
        assertEquals(HttpStatus.CONFLICT, response.getStatusCode());

        var body = response.getBody();

        assertNotNull(body);
        assertEquals(409, body.status());
        assertEquals("Conflict", body.error());
        assertEquals("Email address already exists", body.message());
        assertEquals("/api/test", body.path());
    }

    @Test
    public void shouldReturnBadRequestWhenValidationFails() throws NoSuchMethodException {
        // Arrange
        MapBindingResult bindingResult = new MapBindingResult(
                new HashMap<>(),
                "registerUserRequest"
        );

        bindingResult.rejectValue(
                "username",
                "NotBlank",
                "must not be blank"
        );

        bindingResult.rejectValue(
                "email",
                "Email",
                "must be a well-formed email address"
        );

        MethodParameter parameter = new MethodParameter(
                GlobalExceptionHandlerTest.class.getDeclaredMethod(
                        "sampleEndpoint",
                        RegisterUserRequest.class
                ),
                0
        );

        MethodArgumentNotValidException validationException =
                new MethodArgumentNotValidException(parameter, bindingResult);

        // Act
        var response = handler.handleValidationException(
                validationException,
                request
        );

        // Assert
        assertEquals(HttpStatus.BAD_REQUEST, response.getStatusCode());

        var body = response.getBody();

        assertNotNull(body);
        assertEquals(400, body.status());
        assertEquals("Bad Request", body.error());

        assertEquals(
                "username: must not be blank; email: must be a well-formed email address",
                body.message()
        );

        assertEquals("/api/test", body.path());
    }

    // Used to provide method parameter metadata to MethodParameter.
    private void sampleEndpoint(RegisterUserRequest request) {
    }
}
