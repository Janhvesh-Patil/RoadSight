package com.roadsight.common;

import jakarta.servlet.http.HttpServletRequest;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.Mockito;
import org.mockito.junit.jupiter.MockitoExtension;

import static org.junit.jupiter.api.Assertions.*;

@ExtendWith(MockitoExtension.class)
class GlobalExceptionHandlerTest {

    private final GlobalExceptionHandler handler = new GlobalExceptionHandler();
    private final Exception exception = new Exception("Internal Server Error, Please try again later");
    @Mock
    private HttpServletRequest request;

    @BeforeEach
    public void setUp() {
        Mockito.when(request.getRequestURI())
                .thenReturn("/api/test");
    }

    @Test
    public void shouldReturnInternalServerError() {
        // Verify response has HTTP status 500
        int statusCode = handler.handleUnexpectedException(exception, request).getStatusCode().value();
        assertEquals(500, statusCode);
    }

    @Test
    public void shouldReturnExpectedErrorResponse() {
        /*
            Verify the response body contains:
                Field	    Expected value
                timestamp	Not null
                status	    500
                error	    Internal Server Error
                message	    An unexpected error occurred. Please try again later.
        */
        var responseBody = handler
                .handleUnexpectedException(exception, request)
                .getBody();

        assertNotNull(responseBody);
        assertNotNull(responseBody.timestamp());
        assertEquals(500, responseBody.status());
        assertEquals("Internal Server Error", responseBody.error());
        assertEquals("An unexpected error occurred. Please try again later.",
                responseBody.message());
    }

    @Test
    public void shouldIncludeRequestUri() {
        /*
            Verify /api/test is returned in the response's path field
        */
        var response = handler.handleUnexpectedException(exception, request);
        var body = response.getBody();

        assertNotNull(body);
        assertEquals("/api/test", body.path());
    }
}