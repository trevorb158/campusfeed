package com.campusfeed.api.auth;

import jakarta.validation.Valid;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/students/me/profile")
public class StudentProfileController {

    private final StudentProfileService profileService;

    public StudentProfileController(StudentProfileService profileService) {
        this.profileService = profileService;
    }

    @GetMapping
    public StudentProfileResponse get(@AuthenticationPrincipal Jwt jwt) {
        return profileService.get(Long.valueOf(jwt.getSubject()));
    }

    @PutMapping
    public StudentProfileResponse update(
            @AuthenticationPrincipal Jwt jwt,
            @Valid @RequestBody StudentProfileRequest request) {
        return profileService.update(Long.valueOf(jwt.getSubject()), request);
    }
}
