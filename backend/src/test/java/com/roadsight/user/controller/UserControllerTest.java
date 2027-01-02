package com.roadsight.user.controller;

import com.roadsight.common.GlobalExceptionHandler;
import com.roadsight.user.dto.RegisterUserRequest;
import com.roadsight.user.dto.UserResponse;
import com.roadsight.user.entity.Role;
import com.roadsight.user.service.UserService;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.http.MediaType;
import org.springframework.context.annotation.Import;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import java.time.Instant;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@WebMvcTest(UserController.class)
@AutoConfigureMockMvc(addFilters = false)
@Import(GlobalExceptionHandler.class)
public class UserControllerTest {
    @Autowired
    private MockMvc mockMvc;

    @MockitoBean
    private UserService userService;

    @Test
    public void shouldRegisterUserAndReturnCreated() throws Exception {
        // Arrange
        Instant createdAt = Instant.parse("2027-01-02T08:00:00Z");

        UserResponse userResponse = new UserResponse(
                1L,
                "testuser",
                "test@roadsight.com",
                "9876543210",
                Role.INSPECTOR,
                true,
                createdAt
        );

        when(userService.register(any(RegisterUserRequest.class)))
                .thenReturn(userResponse);

        String requestBody = """
                {
                    "username": "testuser",
                    "email": "test@roadsight.com",
                    "password": "StrongPassword123",
                    "phoneNumber": "9876543210"
                }
                """;

        // Act and Assert
        mockMvc.perform(post("/api/v1/users/register")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(requestBody))
                .andExpect(status().isCreated())
                .andExpect(content().contentTypeCompatibleWith(MediaType.APPLICATION_JSON))
                .andExpect(jsonPath("$.userId").value(1))
                .andExpect(jsonPath("$.username").value("testuser"))
                .andExpect(jsonPath("$.email").value("test@roadsight.com"))
                .andExpect(jsonPath("$.phoneNumber").value("9876543210"))
                .andExpect(jsonPath("$.role").value("INSPECTOR"))
                .andExpect(jsonPath("$.active").value(true))
                .andExpect(jsonPath("$.createdAt").value(createdAt.toString()))
                .andExpect(jsonPath("$.password").doesNotExist())
                .andExpect(jsonPath("$.passwordHash").doesNotExist());

        verify(userService).register(any(RegisterUserRequest.class));
    }
}
