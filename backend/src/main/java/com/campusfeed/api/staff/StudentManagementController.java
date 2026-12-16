package com.campusfeed.api.staff;

import com.campusfeed.api.auth.StudentProfileResponse;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/staff/students")
public class StudentManagementController {
    private final StudentManagementService service;

    public StudentManagementController(StudentManagementService service) { this.service = service; }

    @GetMapping
    public StudentManagementService.Students list(@AuthenticationPrincipal Jwt jwt,
                                                   @RequestParam(defaultValue = "0") int page) {
        return service.list(Long.valueOf(jwt.getSubject()), page);
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public StudentProfileResponse create(@AuthenticationPrincipal Jwt jwt,
                                         @Valid @RequestBody StudentManagementRequest request) {
        return service.save(Long.valueOf(jwt.getSubject()), null, request);
    }

    @PutMapping("/{id}")
    public StudentProfileResponse update(@AuthenticationPrincipal Jwt jwt, @PathVariable Long id,
                                         @Valid @RequestBody StudentManagementRequest request) {
        return service.save(Long.valueOf(jwt.getSubject()), id, request);
    }
}
