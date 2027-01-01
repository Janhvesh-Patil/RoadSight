package com.roadsight.user.dto;

import com.roadsight.user.entity.Role;

import java.time.Instant;

public record UserResponse(Long userId, String username, String email, String phoneNumber,
                           Role role, boolean active, Instant createdAt) {

}
