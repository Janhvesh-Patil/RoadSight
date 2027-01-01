package com.roadsight.user.service;

import com.roadsight.user.dto.RegisterUserRequest;
import com.roadsight.user.dto.UserResponse;
import com.roadsight.user.entity.Role;
import com.roadsight.user.entity.User;
import com.roadsight.user.exceptions.UserAlreadyExistsException;
import com.roadsight.user.repository.UserRepository;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class UserService {
    private final UserRepository userRepository;
    private final PasswordEncoder passwordEncoder;

    public UserService(UserRepository userRepository, PasswordEncoder passwordEncoder) {
        this.userRepository = userRepository;
        this.passwordEncoder = passwordEncoder;
    }

    @Transactional
    public UserResponse register(RegisterUserRequest request) {
        if (userRepository.existsByUsername(request.username())) {
            throw new UserAlreadyExistsException("Username already exists");
        }

        if (userRepository.existsByEmail(request.email())) {
            throw new UserAlreadyExistsException("Email address already exists");
        }

        String encodedPassword = passwordEncoder.encode(request.password());

        var user = new User(request.username(), request.email(), encodedPassword, Role.INSPECTOR);

        if (request.phoneNumber() != null && !request.phoneNumber().isBlank()) {
            user.setPhoneNumber(request.phoneNumber());
        }

        User savedUser = userRepository.save(user);

        return new UserResponse(savedUser.getUserId(), savedUser.getUsername(), savedUser.getEmail(),
                savedUser.getPhoneNumber(), savedUser.getRole(), savedUser.isActive(),
                savedUser.getCreatedAt());
    }
}
